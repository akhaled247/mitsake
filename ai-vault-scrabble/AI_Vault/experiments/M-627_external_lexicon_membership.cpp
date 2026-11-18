// SPDX-License-Identifier: GPL-3.0-or-later
// Standalone external validation helper for the M627 Quackle test harness.
// This file is a separately built test tool; it is not linked into Mitsake.
#include <fstream>
#include <iostream>
#include <string>
#include <vector>

#include "datamanager.h"
#include "generator.h"
#include "lexiconparameters.h"

int main(int argc, char **argv) {
    if (argc != 3) {
        std::cerr << "usage: validator <dawg-path> <nwl23-text-path>\n";
        return 2;
    }

    Quackle::DataManager manager;
    manager.setAppDataDirectory(".");
    manager.lexiconParameters()->loadDawg(argv[1]);
    if (!manager.lexiconParameters()->hasSomething()) {
        std::cerr << "Quackle did not load the DAWG\n";
        return 3;
    }

    std::ifstream words(argv[2]);
    if (!words) {
        std::cerr << "cannot read source lexicon\n";
        return 4;
    }

    Quackle::Generator generator;
    std::string word;
    std::size_t total = 0;
    std::vector<std::string> rejected;
    while (std::getline(words, word)) {
        if (!word.empty() && word.back() == '\r') word.pop_back();
        if (word.empty()) continue;
        ++total;
        const auto encoded = manager.alphabetParameters()->encode(UVString(word));
        if (!generator.isAcceptableWord(encoded)) rejected.push_back(word);
    }

    const std::vector<std::string> invalid = {
        "ZZZNOTANWLWORD", "ZXQJVK", "QZXQZXQ"
    };
    std::vector<std::string> false_accepted;
    for (const auto &candidate : invalid) {
        const auto encoded = manager.alphabetParameters()->encode(UVString(candidate));
        if (generator.isAcceptableWord(encoded)) false_accepted.push_back(candidate);
    }

    std::cout << "source_words=" << total << " rejected_source_words=" << rejected.size()
              << " false_accepted_controls=" << false_accepted.size() << "\n";
    if (!rejected.empty()) {
        for (const auto &item : rejected) std::cerr << "rejected: " << item << "\n";
    }
    if (!false_accepted.empty()) {
        for (const auto &item : false_accepted) std::cerr << "unexpectedly accepted: " << item << "\n";
    }
    return (total == 212868 && rejected.empty() && false_accepted.empty()) ? 0 : 1;
}
