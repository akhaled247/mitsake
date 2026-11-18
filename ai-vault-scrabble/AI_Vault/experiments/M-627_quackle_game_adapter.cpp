// SPDX-License-Identifier: GPL-3.0-or-later
// Standalone M627 matchup adapter. This is an external test harness, not product code.
#include <QCoreApplication>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>

#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <string>
#include <sys/types.h>
#include <sys/wait.h>
#include <unistd.h>
#include <vector>

#include "alphabetparameters.h"
#include "computerplayer.h"
#include "computerplayercollection.h"
#include "datamanager.h"
#include "game.h"
#include "lexiconparameters.h"
#include "resolvent.h"
#include "strategyparameters.h"
#include "trademarkedboards.h"

using namespace Quackle;
using Clock = std::chrono::steady_clock;

static const char *kPython = "/mnt/c/GitHub/scrabble/mitsake/.venv/Scripts/python.exe";
static const char *kWorker = "C:\\GitHub\\scrabble\\mitsake\\scripts\\m627_quackle_worker.py";
static const char *kData = "/mnt/c/Users/abdul/AppData/Local/Temp/mitsake-quackle-source-audit/data";
static const char *kDawg = "/mnt/c/Users/abdul/AppData/Local/Temp/mitsake-quackle-source-audit/data/lexica/nwl23.dawg";
static const char *kGaddag = "/mnt/c/Users/abdul/AppData/Local/Temp/mitsake-quackle-source-audit/data/lexica/nwl23.gaddag";

class DeadlineDispatch final : public ComputerDispatch {
public:
    void reset() { deadline = Clock::now() + std::chrono::milliseconds(2000); }
    bool shouldAbort() override { return Clock::now() >= deadline; }
    void signalFractionDone(double) override {}
private:
    Clock::time_point deadline = Clock::now() + std::chrono::milliseconds(2000);
};

class PythonWorker {
public:
    explicit PythonWorker(unsigned seed) {
        int toChild[2], fromChild[2];
        if (pipe(toChild) || pipe(fromChild)) { error = "pipe creation failed"; return; }
        pid = fork();
        if (pid == 0) {
            dup2(toChild[0], STDIN_FILENO);
            dup2(fromChild[1], STDOUT_FILENO);
            close(toChild[0]); close(toChild[1]); close(fromChild[0]); close(fromChild[1]);
            const std::string seedText = std::to_string(seed);
            setenv("M627_GAME_SEED", seedText.c_str(), 1);
            execl(kPython, "python.exe", "-u", kWorker, static_cast<char *>(nullptr));
            _exit(127);
        }
        close(toChild[0]); close(fromChild[1]);
        if (pid < 0) { error = "fork failed"; return; }
        input = fdopen(toChild[1], "w");
        output = fdopen(fromChild[0], "r");
        if (!input || !output) { error = "pipe stream setup failed"; return; }
        const QJsonObject ready = readObject();
        if (!error.empty()) return;
        if (!ready.value("ready").toBool() || ready.value("source_words").toInt() != 212868
            || ready.value("playable_words").toInt() != 196601)
            error = "worker initialization/lexicon count mismatch";
    }

    ~PythonWorker() {
        if (input) { fclose(input); input = nullptr; }
        if (output) { fclose(output); output = nullptr; }
        if (pid > 0) { int status = 0; waitpid(pid, &status, 0); }
    }

    QJsonObject request(const QJsonObject &request) {
        if (!error.empty()) return {};
        const QByteArray bytes = QJsonDocument(request).toJson(QJsonDocument::Compact);
        if (fprintf(input, "%s\n", bytes.constData()) < 0 || fflush(input) != 0) {
            error = "worker request write failed"; return {};
        }
        return readObject();
    }

    const std::string &failure() const { return error; }

private:
    QJsonObject readObject() {
        char line[1 << 20];
        if (!output || !fgets(line, sizeof(line), output)) { error = "worker response read failed"; return {}; }
        const auto doc = QJsonDocument::fromJson(QByteArray(line));
        if (!doc.isObject()) { error = "worker emitted invalid JSON"; return {}; }
        const auto obj = doc.object();
        if (obj.contains("error")) error = obj.value("error").toString().toStdString();
        return obj;
    }

    pid_t pid = -1;
    FILE *input = nullptr;
    FILE *output = nullptr;
    std::string error;
};

static QChar visibleChar(Letter letter, bool blank = false) {
    const auto &alpha = *QUACKLE_ALPHABET_PARAMETERS;
    const UVString visible = alpha.userVisible(alpha.clearBlankness(letter));
    if (visible.empty()) return QChar('?');
    QChar ch(static_cast<ushort>(static_cast<unsigned char>(visible[0])));
    return blank ? ch.toLower() : ch.toUpper();
}

class MitsakeBridgePlayer final : public ComputerPlayer {
public:
    explicit MitsakeBridgePlayer(unsigned seed) : worker(seed) {
        m_name = MARK_UV("Mitsake Bridge");
        m_id = 927;
    }
    Move move() override {
        if (!worker.failure().empty()) { fail(worker.failure()); return Move::createNonmove(); }
        GamePosition &pos = currentPosition();
        const Board &board = pos.board();
        const auto &alpha = *QUACKLE_ALPHABET_PARAMETERS;
        QJsonArray rows;
        for (int r = 0; r < board.height(); ++r) {
            QString row;
            for (int c = 0; c < board.width(); ++c) {
                const Letter letter = board.letter(r, c);
                row.append(alpha.isSomeLetter(letter) ? visibleChar(letter, board.isBlank(r, c)) : QChar('.'));
            }
            rows.append(row);
        }

        const Player &us = pos.currentPlayer();
        const Player &them = *pos.nextPlayer();
        QString rack;
        for (Letter letter : us.rack().tiles()) rack.append(visibleChar(letter, alpha.isBlankLetter(letter)));
        const Bag unseen = pos.unseenBag();
        QJsonObject counts;
        for (Letter letter : unseen.tiles()) {
            const QString token = QString(visibleChar(letter, alpha.isBlankLetter(letter)));
            counts[token] = counts.value(token).toInt() + 1;
        }

        QJsonObject request;
        request["board"] = rows;
        request["rack"] = rack;
        request["unseen"] = counts;
        request["bag_count"] = pos.bag().size();
        request["opponent_rack_size"] = static_cast<int>(them.rack().size());
        QJsonArray scores; scores.append(us.score()); scores.append(them.score());
        request["scores"] = scores;
        request["consecutive_zeros"] = pos.scorelessTurnsInARow();

        const auto started = Clock::now();
        const QJsonObject reply = worker.request(request);
        lastWallMs = std::chrono::duration<double, std::milli>(Clock::now() - started).count();
        if (!worker.failure().empty()) { fail(worker.failure()); return Move::createNonmove(); }
        Move chosen;
        const QString kind = reply.value("kind").toString();
        if (kind == "pass") {
            chosen = Move::createPassMove();
        } else if (kind == "exchange") {
            QString exchange;
            for (const auto &v : reply.value("exchange").toArray()) {
                const QString ch = v.toString();
                exchange.append(ch == "?" ? QChar(QUACKLE_BLANK_MARK) : ch[0].toUpper());
            }
            chosen = Move::createExchangeMove(alpha.encode(exchange.toStdString()), false);
        } else if (kind == "play") {
            const bool horizontal = reply.value("direction").toString() == "H";
            const int row = reply.value("row").toInt();
            const int col = reply.value("col").toInt();
            const QString mainWord = reply.value("main_word").toString().toUpper();
            std::map<std::pair<int, int>, QJsonObject> placements;
            for (const auto &v : reply.value("placements").toArray()) {
                const auto p = v.toObject();
                placements[{p.value("row").toInt(), p.value("col").toInt()}] = p;
            }
            LetterString word;
            for (int i = 0; i < mainWord.size(); ++i) {
                const int r = row + (horizontal ? 0 : i);
                const int c = col + (horizontal ? i : 0);
                if (alpha.isSomeLetter(board.letter(r, c))) {
                    word += QUACKLE_PLAYED_THRU_MARK;
                } else {
                    const auto found = placements.find({r, c});
                    if (found == placements.end()) { fail("main word and placements disagree"); return Move::createNonmove(); }
                    const auto p = found->second;
                    const QString letter = p.value("letter").toString().toUpper();
                    UVString leftover;
                    LetterString encoded = alpha.encode(letter.toStdString(), &leftover);
                    if (encoded.size() != 1 || !leftover.empty()) { fail("unencodable placement letter"); return Move::createNonmove(); }
                    Letter tile = encoded[0];
                    if (p.value("is_blank").toBool()) tile = alpha.setBlankness(tile);
                    word += tile;
                }
            }
            chosen = Move::createPlaceMove(row, col, horizontal, word);
        } else {
            fail("unknown action kind: " + kind.toStdString()); return Move::createNonmove();
        }

        const int validity = pos.validateMove(chosen);
        if (validity != GamePosition::ValidMove) {
            fail("Quackle rejected returned move validity=" + std::to_string(validity));
            return Move::createNonmove();
        }
        pos.scoreMove(chosen);
        lastMove = QString::fromStdString(chosen.toString());
        ++decisions;
        return chosen;
    }
    ComputerPlayer *clone() override { return new MitsakeBridgePlayer(seed); }
    void setSeed(unsigned value) { seed = value; }
    bool failed() const { return !failure.empty(); }
    const std::string &failureText() const { return failure; }
    double lastWallMs = 0.0;
    QString lastMove;
    unsigned decisions = 0;
private:
    void fail(std::string why) { failure = std::move(why); }
    unsigned seed = 1;
    PythonWorker worker;
    std::string failure;
};

int main(int argc, char **argv) {
    QCoreApplication app(argc, argv);
    if (argc != 3) { std::cerr << "usage: M627_adapter <seed> <mitsake-seat-0-or-1>\n"; return 2; }
    const unsigned seed = static_cast<unsigned>(std::strtoul(argv[1], nullptr, 10));
    const int mitsakeSeat = std::atoi(argv[2]);
    if (mitsakeSeat != 0 && mitsakeSeat != 1) return 2;

    DataManager manager;
    manager.setAppDataDirectory(kData);
    manager.setUserDataDirectory(kData);
    manager.setBackupLexicon("default_english");
    manager.setBoardParameters(new ScrabbleBoard());
    manager.seedRandomNumbers(seed);
    manager.lexiconParameters()->loadDawg(kDawg);
    manager.lexiconParameters()->loadGaddag(kGaddag);
    if (!manager.lexiconParameters()->hasDawg() || !manager.lexiconParameters()->hasGaddag()) {
        std::cerr << "Quackle did not load the generated NWL23 DAWG/GADDAG\n"; return 3;
    }
    manager.strategyParameters()->initialize("nwl23");
    manager.setComputerPlayers(ComputerPlayerCollection::fullCollection());

    TorontoPlayer toronto;
    toronto.setParameters(ComputerParameters{2, false});
    toronto.setThreadCount(1, ThreadQoS::Balanced);
    MitsakeBridgePlayer mitsake(seed);
    mitsake.setThreadCount(1, ThreadQoS::Balanced);
    DeadlineDispatch deadline;
    toronto.setDispatch(&deadline);
    mitsake.setDispatch(&deadline);

    PlayerList players;
    for (int seat = 0; seat < 2; ++seat) {
        if (seat == mitsakeSeat) {
            Player p(MARK_UV("Mitsake"), Player::ComputerPlayerType, seat);
            p.setAbbreviatedName(MARK_UV("M")); p.setComputerPlayer(&mitsake); players.push_back(p);
        } else {
            Player p(MARK_UV("Quackle Toronto 2s"), Player::ComputerPlayerType, seat);
            p.setAbbreviatedName(MARK_UV("Q")); p.setComputerPlayer(&toronto); players.push_back(p);
        }
    }
    Game game;
    game.setPlayers(players);
    game.associateKnownComputerPlayers();
    game.addPosition();

    int plies = 0, deadlineOverruns = 0;
    std::vector<double> quackleTimes, mitsakeTimes;
    QJsonArray plyRows;
    while (!game.currentPosition().gameOver() && plies < 200) {
        deadline.reset();
        const int currentId = game.currentPosition().currentPlayer().id();
        ComputerPlayer *player = game.computerPlayer(currentId);
        const auto started = Clock::now();
        const Move made = game.haveComputerPlay(player);
        const double wallMs = std::chrono::duration<double, std::milli>(Clock::now() - started).count();
        if (wallMs > 2100.0) ++deadlineOverruns;
        if (player == &mitsake) {
            mitsakeTimes.push_back(wallMs);
            if (mitsake.failed()) { std::cerr << "Mitsake bridge failure: " << mitsake.failureText() << "\n"; return 4; }
        } else quackleTimes.push_back(wallMs);
        QJsonObject ply; ply["engine"] = player == &mitsake ? "Mitsake" : "Quackle";
        ply["move"] = QString::fromStdString(made.toString()); ply["score"] = made.score;
        ply["wall_ms"] = wallMs; plyRows.append(ply);
        ++plies;
    }
    if (plies >= 200 || !game.currentPosition().gameOver()) { std::cerr << "game failed to terminate\n"; return 5; }

    const PlayerList finalPlayers = game.currentPosition().endgameAdjustedScores();
    int mScore = 0, qScore = 0;
    for (const Player &p : finalPlayers) {
        if (p.abbreviatedName() == MARK_UV("M")) mScore = p.score();
        else qScore = p.score();
    }
    QJsonObject result;
    result["seed"] = static_cast<qint64>(seed); result["mitsake_seat"] = mitsakeSeat;
    result["terminal"] = true; result["plies"] = plies;
    result["mitsake_score"] = mScore; result["quackle_score"] = qScore;
    result["mitsake_spread"] = mScore - qScore;
    result["deadline_overruns_gt_2100ms"] = deadlineOverruns;
    result["mitsake_decisions"] = static_cast<int>(mitsake.decisions);
    QJsonArray mt, qt;
    for (double x : mitsakeTimes) mt.append(x);
    for (double x : quackleTimes) qt.append(x);
    result["mitsake_decision_wall_ms"] = mt; result["quackle_decision_wall_ms"] = qt;
    result["mitsake_move"] = mitsake.lastMove;
    QJsonArray finalScoreRows;
    for (const Player &p : finalPlayers) {
        QJsonObject row; row["name"] = QString::fromStdString(p.name());
        row["abbreviated_name"] = QString::fromStdString(p.abbreviatedName());
        row["score"] = p.score(); finalScoreRows.append(row);
    }
    result["final_players"] = finalScoreRows; result["plies_log"] = plyRows;
    std::cout << QJsonDocument(result).toJson(QJsonDocument::Compact).constData() << std::endl;
    return 0;
}
