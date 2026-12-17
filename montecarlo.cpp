// Implementacion opcional C++17, sin dependencias externas.
#include <charconv>
#include <cstdint>
#include <iostream>
#include <string_view>
bool parse(std::string_view arg, std::uint32_t& out) {
    auto end = arg.data() + arg.size();
    auto result = std::from_chars(arg.data(), end, out);
    return result.ec == std::errc{} && result.ptr == end;
}
int main(int argc, char** argv) {
    std::uint32_t n = 2000, seed = 42;
    if (argc > 3 || (argc > 1 && !parse(argv[1], n)) ||
        (argc > 2 && !parse(argv[2], seed)) || n == 0 || n > 1000000) {
        std::cerr << "Uso: montecarlo [corridas 1..1000000] [semilla uint32]\n";
        return 1;
    }
    struct Model { const char* key; double ok, adjust; };
    Model models[] = {{"local",.82,.13},{"vps",.91,.06},{"cloud",.95,.03}};
    std::cout << "key,trials,seed,success,adjust,extra\n";
    for (auto m : models) {
        std::uint32_t state = seed, ok = 0, adjust = 0;
        for (std::uint32_t i=0; i<n; ++i) {
            state = 1664525u * state + 1013904223u;
            const double r = state / 4294967296.0;
            if (r < m.ok) ++ok;
            else if (r < m.ok + m.adjust) ++adjust;
        }
        std::cout << m.key << ',' << n << ',' << seed << ',' << ok << ','
                  << adjust << ',' << n-ok-adjust << '\n';
    }
}
