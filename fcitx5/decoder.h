// SPDX-License-Identifier: GPL-3.0-only
#pragma once

#include <cstddef>
#include <istream>
#include <string>
#include <string_view>
#include <unordered_map>
#include <unordered_set>
#include <vector>

namespace tsuanlo {

struct Candidate {
    std::string text;
    size_t consumed; // Number of typed keys, even for a completion.
    std::vector<size_t> words; // Dictionary entries, with their full readings.
};

struct Conversion {
    std::string roman;
    bool complete = false;
    std::vector<Candidate> candidates;
};

class Decoder {
public:
    Decoder(std::istream &sounds, std::istream &words, std::istream &priority,
            std::istream &personal, std::istream &history);
    Conversion convert(std::string_view keys, bool personalized) const;
    void learn(const Candidate &choice);
    std::string history() const;

private:
    struct Word {
        std::string code, text;
        size_t syllables;
        int priority;
        bool personal;
        unsigned count = 0;
    };

    std::vector<size_t> parse(std::string_view keys, Conversion &result) const;
    std::vector<Word>::const_iterator lowerBound(std::string_view code) const;

    std::unordered_map<std::string, std::string> sounds_;
    std::unordered_map<size_t, std::unordered_set<std::string>> preceding_;
    std::vector<Word> words_; // Sorted by code, stable within each group.
    size_t longest_ = 0;
};

} // namespace tsuanlo
