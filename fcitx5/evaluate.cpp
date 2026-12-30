// SPDX-License-Identifier: GPL-3.0-only
// Offline evaluation reads "keys expected-text" and reports first-page ranks.
// Do not load Fcitx, the user's personal dictionary or their input history.
#include "decoder.h"
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>

int main(int argc, char **argv) {
    if (argc != 2) return 2;
    std::filesystem::path dir(argv[1]);
    std::ifstream sounds(dir / "syllables.tsv"), words(dir / "words.tsv"),
        priority(dir / "priority.tsv");
    if (!sounds || !words || !priority) return 1;
    std::istringstream personal, history;
    tsuanlo::Decoder decoder(sounds, words, priority, personal, history);
    std::string keys, text;
    while (std::cin >> keys >> text) {
        auto rank = [&]() {
            auto result = decoder.convert(keys, false);
            for (size_t i = 0; i < result.candidates.size() && i < 5; ++i) {
                auto &item = result.candidates[i];
                if (item.consumed == keys.size() && item.text == text) return i + 1;
            }
            return size_t{0};
        };
        auto full = rank();
        keys.pop_back();
        std::cout << full << ' ' << rank() << '\n';
    }
}
