// SPDX-License-Identifier: GPL-3.0-or-later
// Standalone M627 matchup adapter. This is an external test harness, not product code.
#include <QCoreApplication>
#include <QJsonArray>
#include <QJsonDocument>
#include <QJsonObject>

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <map>
#include <memory>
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
static const char *kWorker = "C:\\GitHub\\scrabble\\.tools\\quackle-35e11bb\\m1126_worker.py";
static const char *kData = "/mnt/c/GitHub/scrabble/.tools/quackle-35e11bb/source/data";
static const char *kDawg = "/mnt/c/GitHub/scrabble/.tools/quackle-35e11bb/local-nwl23.dawg";
static const char *kGaddag = "/mnt/c/GitHub/scrabble/.tools/quackle-35e11bb/local-nwl23.gaddag";

class DeadlineDispatch final : public ComputerDispatch {
public:
    void reset(double remainingMs = 2000.0) { deadline = Clock::now() + std::chrono::duration_cast<Clock::duration>(std::chrono::duration<double, std::milli>(std::min(2000.0, std::max(1.0, remainingMs)))); }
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
        const char *depthText = std::getenv("M1126_ROLLOUT_DEPTH");
        const int expectedDepth = depthText ? std::atoi(depthText) : 1;
        if (!ready.value("ready").toBool() || ready.value("source_words").toInt() != 212868
            || ready.value("playable_words").toInt() != 196601
            || ready.value("rollout_depth").toInt() != expectedDepth
            || ready.value("candidates").toInt() != 6 || ready.value("trials").toInt() != 4
            || std::abs(ready.value("rollout_depth_ms_cap").toDouble() - 2000.0) > 0.001
            || std::abs(ready.value("total_decision_deadline_ms").toDouble() - 2000.0) > 0.001)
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

class AuditLog {
public:
    explicit AuditLog(const std::string &path) : out(std::fopen(path.c_str(), "w")) {}
    ~AuditLog() { if (out) std::fclose(out); }
    bool good() const { return out != nullptr && !failed; }
    void write(const QJsonObject &row) {
        if (!good()) return;
        const QByteArray bytes = QJsonDocument(row).toJson(QJsonDocument::Compact) + "\n";
        failed = std::fwrite(bytes.constData(), 1, static_cast<size_t>(bytes.size()), out) != static_cast<size_t>(bytes.size())
            || std::fflush(out) != 0 || fsync(fileno(out)) != 0;
    }
private:
    FILE *out = nullptr;
    bool failed = false;
};

static QJsonObject publicView(const GamePosition &pos, double remainingMs) {
    const Board &board = pos.board();
    const auto &alpha = *QUACKLE_ALPHABET_PARAMETERS;
    QJsonObject view;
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
    QJsonObject unseen;
    const Bag unknown = pos.unseenBag();
    for (Letter letter : unknown.tiles()) {
        const QString token(visibleChar(letter, alpha.isBlankLetter(letter)));
        unseen[token] = unseen.value(token).toInt() + 1;
    }
    QJsonArray scores; scores.append(us.score()); scores.append(them.score());
    view["board"] = rows; view["rack"] = rack; view["unseen"] = unseen;
    view["bag_count"] = pos.bag().size(); view["opponent_rack_size"] = static_cast<int>(them.rack().size());
    view["scores"] = scores; view["actor_seat"] = pos.currentPlayer().id();
    view["consecutive_zeros"] = pos.scorelessTurnsInARow(); view["remaining_ms"] = remainingMs;
    return view;
}

static QJsonObject actionJson(const Move &move, const Board &board) {
    QJsonObject action;
    if (move.action == Move::Pass) { action["kind"] = "pass"; return action; }
    if (move.action == Move::Exchange || move.action == Move::BlindExchange) {
        action["kind"] = "exchange"; QJsonArray letters;
        for (Letter letter : move.tiles()) letters.append(QString(visibleChar(letter, QUACKLE_ALPHABET_PARAMETERS->isBlankLetter(letter))));
        action["exchange"] = letters; return action;
    }
    if (move.action != Move::Place) { action["kind"] = "invalid"; return action; }
    action["kind"] = "play"; action["row"] = move.startrow; action["col"] = move.startcol;
    action["direction"] = move.horizontal ? "H" : "V";
    QJsonArray placements;
    int index = 0;
    for (Letter letter : move.tiles()) {
        const int row = move.startrow + (move.horizontal ? 0 : index);
        const int col = move.startcol + (move.horizontal ? index : 0);
        ++index;
        if (Move::isAlreadyOnBoard(letter)) continue;
        QJsonObject p; p["row"] = row; p["col"] = col;
        p["letter"] = QString(visibleChar(letter, QUACKLE_ALPHABET_PARAMETERS->isBlankLetter(letter))).toUpper();
        p["is_blank"] = QUACKLE_ALPHABET_PARAMETERS->isBlankLetter(letter);
        placements.append(p);
    }
    action["placements"] = placements; action["notation"] = QString::fromStdString(move.toString());
    return action;
}

static Move mapNonplayReply(const QJsonObject &reply, const AlphabetParameters &alpha) {
    const QString kind = reply.value("kind").toString();
    if (kind == "pass") return Move::createPassMove();
    if (kind != "exchange") return Move::createNonmove();
    QString exchange;
    for (const auto &v : reply.value("exchange").toArray()) {
        const QString ch = v.toString();
        if (ch.size() != 1) return Move::createNonmove();
        exchange.append(ch == "?" ? QChar(QUACKLE_BLANK_MARK) : ch[0].toUpper());
    }
    return Move::createExchangeMove(alpha.encode(exchange.toStdString()), false);
}

class MitsakeBridgePlayer final : public ComputerPlayer {
public:
    explicit MitsakeBridgePlayer(unsigned seed, double *chargedBySeat = nullptr) : worker(seed), chargedBySeat(chargedBySeat) {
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
        const int actorSeat = pos.currentPlayer().id();
        request["remaining_ms"] = chargedBySeat ? std::max(1.0, 60000.0 - chargedBySeat[actorSeat]) : 60000.0;

        const auto started = Clock::now();
        const QJsonObject reply = worker.request(request);
        lastReply = QString::fromUtf8(QJsonDocument(reply).toJson(QJsonDocument::Compact));
        lastWallMs = std::chrono::duration<double, std::milli>(Clock::now() - started).count();
        if (!worker.failure().empty()) { fail(worker.failure()); return Move::createNonmove(); }
        Move chosen;
        const QString kind = reply.value("kind").toString();
        if (kind == "pass" || kind == "exchange") {
            chosen = mapNonplayReply(reply, alpha);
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
    ComputerPlayer *clone() override { return new MitsakeBridgePlayer(seed, chargedBySeat); }
    void setSeed(unsigned value) { seed = value; }
    bool failed() const { return !failure.empty(); }
    const std::string &failureText() const { return failure; }
    double lastWallMs = 0.0;
    QString lastMove;
    QString lastReply;
    unsigned decisions = 0;
private:
    void fail(std::string why) { failure = std::move(why); }
    unsigned seed = 1;
    PythonWorker worker;
    double *chargedBySeat = nullptr;
    std::string failure;
};

int main(int argc, char **argv) {
    QCoreApplication app(argc, argv);
    const bool preflight = argc == 2 && std::string(argv[1]) == "--preflight";
    if (!preflight && argc != 4) { std::cerr << "usage: M1090_adapter <seed> <mitsake-seat-0-or-1> <trace.jsonl> | --preflight\n"; return 2; }
    const unsigned seed = preflight ? 1U : static_cast<unsigned>(std::strtoul(argv[1], nullptr, 10));
    const int mitsakeSeat = preflight ? 0 : std::atoi(argv[2]);
    if (mitsakeSeat != 0 && mitsakeSeat != 1) return 2;
    std::unique_ptr<AuditLog> audit;
    if (!preflight) {
        audit = std::make_unique<AuditLog>(argv[3]);
        if (!audit->good()) { std::cerr << "cannot open decision trace\n"; return 14; }
    }

    DataManager manager;
    manager.setAppDataDirectory(kData);
    manager.setUserDataDirectory(kData);
    manager.setBackupLexicon("default_english");
    manager.setBoardParameters(new ScrabbleBoard());
    if (!preflight) manager.seedRandomNumbers(seed);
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
    double chargedBySeat[2] = {0.0, 0.0};
    DeadlineDispatch deadline;
    toronto.setDispatch(&deadline);
    MitsakeBridgePlayer mitsake(seed, chargedBySeat);
    mitsake.setThreadCount(4, ThreadQoS::Balanced);
    mitsake.setDispatch(&deadline);

    if (preflight) {
        PlayerList probePlayers;
        Player q(MARK_UV("Toronto probe"), Player::ComputerPlayerType, 0); q.setComputerPlayer(&toronto); probePlayers.push_back(q);
        Player other(MARK_UV("Other"), Player::ComputerPlayerType, 1); other.setComputerPlayer(&toronto); probePlayers.push_back(other);
        Game probe; probe.setPlayers(probePlayers); probe.associateKnownComputerPlayers(); probe.addPosition();
        const GamePosition ordinary = probe.currentPosition();
        toronto.setPosition(ordinary); deadline.reset();
        const auto ordinaryStart = Clock::now(); const Move ordinaryMove = toronto.move();
        const double ordinaryWall = std::chrono::duration<double, std::milli>(Clock::now() - ordinaryStart).count();
        if (ordinaryMove.isAMove() == false || ordinary.validateMove(ordinaryMove) != GamePosition::ValidMove) { std::cerr << "ordinary Toronto move invalid\n"; return 8; }
        {
            AuditLog probeLog("/mnt/c/GitHub/scrabble/.tools/quackle-35e11bb/m1126_preflight_trace.jsonl");
            if (!probeLog.good()) { std::cerr << "cannot open seedless trace probe\n"; return 15; }
            QJsonObject startRow; startRow["event"] = "decision_start"; startRow["actor_seat"] = ordinary.currentPlayer().id();
            startRow["engine"] = "Quackle Toronto"; startRow["view"] = publicView(ordinary, 60000.0); probeLog.write(startRow);
            QJsonObject doneRow; doneRow["event"] = "decision_complete"; doneRow["actor_seat"] = ordinary.currentPlayer().id();
            doneRow["engine"] = "Quackle Toronto"; doneRow["action"] = actionJson(ordinaryMove, ordinary.board());
            doneRow["notation"] = QString::fromStdString(ordinaryMove.toString()); doneRow["score"] = ordinaryMove.score;
            doneRow["wall_ms"] = ordinaryWall; doneRow["valid"] = true; doneRow["clock_forfeit"] = false;
            doneRow["game_over"] = ordinary.gameOver(); probeLog.write(doneRow);
            if (!probeLog.good()) { std::cerr << "seedless trace write failed\n"; return 16; }
        }
        QJsonObject passReply; passReply["kind"] = "pass";
        const Move mappedPass = mapNonplayReply(passReply, *QUACKLE_ALPHABET_PARAMETERS);
        const int passValidity = ordinary.validateMove(mappedPass);
        LetterString exchTiles; exchTiles.push_back(ordinary.currentPlayer().rack().tiles()[0]);
        QJsonObject exchangeReply; exchangeReply["kind"] = "exchange"; QJsonArray exchangeArray;
        exchangeArray.append(QString(visibleChar(exchTiles[0], QUACKLE_ALPHABET_PARAMETERS->isBlankLetter(exchTiles[0]))).toUpper());
        exchangeReply["exchange"] = exchangeArray;
        const Move mappedExchange = mapNonplayReply(exchangeReply, *QUACKLE_ALPHABET_PARAMETERS);
        const int exchangeValidity = ordinary.validateMove(mappedExchange);
        if (passValidity != GamePosition::ValidMove || exchangeValidity != GamePosition::ValidMove) { std::cerr << "pass/exchange validation failed " << passValidity << " " << exchangeValidity << "\n"; return 9; }
        GamePosition late = ordinary;
        late.setBag(Bag(LetterString("ABCDE")));
        toronto.setPosition(late); deadline.reset();
        const auto lateStart = Clock::now(); const Move lateMove = toronto.move();
        const double lateWall = std::chrono::duration<double, std::milli>(Clock::now() - lateStart).count();
        if (lateMove.isAMove() == false || late.validateMove(lateMove) != GamePosition::ValidMove) { std::cerr << "late Toronto move invalid\n"; return 10; }
        mitsake.setPosition(ordinary); const Move championOrdinary = mitsake.move();
        if (!championOrdinary.isAMove() || ordinary.validateMove(championOrdinary) != GamePosition::ValidMove) { std::cerr << "champion ordinary move invalid: " << mitsake.failureText() << " " << championOrdinary.toString() << "\n"; return 11; }
        const Move mappedOriginalRackExchange = mappedExchange;
        if (mappedOriginalRackExchange.action != Move::Exchange || mappedPass.action != Move::Pass) { std::cerr << "nonplay mapping action mismatch\n"; return 12; }
        QJsonObject result; result["preflight"] = true; result["ordinary_move"] = QString::fromStdString(ordinaryMove.toString());
        result["ordinary_valid"] = true; result["ordinary_wall_ms"] = ordinaryWall; result["late_move"] = QString::fromStdString(lateMove.toString());
        result["late_valid"] = true; result["late_wall_ms"] = lateWall; result["pass_valid"] = true; result["exchange_valid"] = true;
        result["champion_ordinary"] = QString::fromStdString(championOrdinary.toString());
        result["mapped_exchange"] = QString::fromStdString(mappedOriginalRackExchange.toString());
        result["mapped_pass"] = QString::fromStdString(mappedPass.toString());
        result["champion_decisions_legal"] = true; result["champion_workers"] = 4;
        std::cout << QJsonDocument(result).toJson(QJsonDocument::Compact).constData() << std::endl;
        return 0;
    }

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
        const int currentId = game.currentPosition().currentPlayer().id();
        const double remainingMs = 60000.0 - chargedBySeat[currentId];
        if (remainingMs <= 0.0) { std::cerr << "cumulative game clock exhausted before decision\n"; return 6; }
        deadline.reset(remainingMs);
        ComputerPlayer *player = game.computerPlayer(currentId);
        const GamePosition before = game.currentPosition();
        QJsonObject startedRow; startedRow["event"] = "decision_start";
        startedRow["actor_seat"] = currentId; startedRow["engine"] = player == &mitsake ? "Mitsake" : "Quackle Toronto";
        startedRow["view"] = publicView(before, remainingMs);
        audit->write(startedRow);
        if (!audit->good()) { std::cerr << "decision-start trace write failed\n"; return 16; }
        const auto started = Clock::now();
        const Move made = game.haveComputerPlay(player);
        const double wallMs = std::chrono::duration<double, std::milli>(Clock::now() - started).count();
        chargedBySeat[currentId] += wallMs;
        const bool clockForfeit = chargedBySeat[currentId] > 60000.0;
        const bool moveValid = made.isAMove() && before.validateMove(made) == GamePosition::ValidMove;
        QJsonObject completedRow; completedRow["event"] = "decision_complete";
        completedRow["actor_seat"] = currentId; completedRow["engine"] = player == &mitsake ? "Mitsake" : "Quackle Toronto";
        completedRow["action"] = actionJson(made, before.board()); completedRow["notation"] = QString::fromStdString(made.toString());
        completedRow["score"] = made.score; completedRow["wall_ms"] = wallMs; completedRow["valid"] = moveValid;
        completedRow["clock_forfeit"] = clockForfeit; completedRow["game_over"] = game.currentPosition().gameOver();
        audit->write(completedRow);
        if (!audit->good()) { std::cerr << "decision-complete trace write failed\n"; return 16; }
        if (clockForfeit) { std::cerr << "cumulative game clock exceeded: " << currentId << " " << chargedBySeat[currentId] << "\n"; return 7; }
        if (wallMs > 2100.0) ++deadlineOverruns;
        if (player == &mitsake) {
            mitsakeTimes.push_back(wallMs);
            if (mitsake.failed()) { std::cerr << "Mitsake bridge failure: " << mitsake.failureText() << "\n"; return 4; }
        } else quackleTimes.push_back(wallMs);
        if (!moveValid) { std::cerr << "game returned invalid move\n"; return 9; }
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
    QJsonObject charged;
    charged["Mitsake"] = chargedBySeat[mitsakeSeat];
    charged["Quackle Toronto"] = chargedBySeat[1 - mitsakeSeat];
    result["charged_game_wall_ms_by_engine"] = charged;
    result["clock_cap_ms_per_side_per_game"] = 60000.0;
    result["decision_budget_ms"] = 2000.0;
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








