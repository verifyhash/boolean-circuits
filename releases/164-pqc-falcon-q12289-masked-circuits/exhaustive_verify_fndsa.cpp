#include <atomic>
#include <algorithm>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <filesystem>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <thread>
#include <unordered_map>
#include <vector>

static constexpr uint32_t Q = 12289;
static constexpr uint32_t HALF_Q = 6145;
static constexpr uint32_t MAX_P = 12288u * 12288u; // 150,994,944

struct Gate {
    uint8_t op; // 0 = AND, 1 = XOR
    uint32_t out, a, b;
};

struct Circuit {
    int n_in = 0, n_out = 0;
    uint32_t n_wires = 0;
    std::vector<Gate> gates;
    std::vector<uint32_t> y_idx;
};

Circuit load_slp(const std::string& path) {
    Circuit c;
    std::ifstream in(path);
    if (!in) {
        std::cerr << "Cannot open " << path << "\n";
        std::exit(1);
    }
    std::unordered_map<std::string, uint32_t> w2i;
    std::vector<std::string> out_names;
    std::string line;
    while (std::getline(in, line)) {
        if (line.empty() || line[0] == '#') continue;
        std::istringstream iss(line);
        std::string tok;
        iss >> tok;
        if (tok == "Inputs:") {
            while (iss >> tok) {
                uint32_t id = (uint32_t)w2i.size();
                w2i[tok] = id;
                c.n_in++;
            }
        } else if (tok == "Outputs:") {
            while (iss >> tok) {
                out_names.push_back(tok);
                c.n_out++;
            }
        } else {
            uint8_t op;
            if (tok == "AND") op = 0;
            else if (tok == "XOR") op = 1;
            else {
                std::cerr << "Forbidden gate op: " << tok << " in " << path << "\n";
                std::exit(1);
            }
            std::string out, a, b;
            iss >> out >> a >> b;
            uint32_t ia = w2i.at(a), ib = w2i.at(b);
            uint32_t io = (uint32_t)w2i.size();
            w2i[out] = io;
            c.gates.push_back({op, io, ia, ib});
        }
    }
    c.n_wires = (uint32_t)w2i.size();
    for (const auto& yn : out_names) c.y_idx.push_back(w2i.at(yn));
    return c;
}

bool verify_2input_exhaustive(const Circuit& c, int mode, int n_threads) {
    // mode: 0=modadd, 1=modsub, 2=modmul
    std::atomic<uint64_t> errors{0};
    auto worker = [&](int tid) {
        std::vector<uint64_t> w(c.n_wires, 0);
        for (uint32_t a = tid; a < Q; a += n_threads) {
            if (errors.load(std::memory_order_relaxed)) return;
            // Preload a bits (broadcast across all 64 lanes)
            for (int bit = 0; bit < 14; ++bit) {
                w[bit] = ((a >> bit) & 1u) ? ~0ULL : 0ULL;
            }
            for (uint32_t b0 = 0; b0 < Q; b0 += 64) {
                uint32_t cnt = (b0 + 64 <= Q) ? 64 : (Q - b0);
                uint64_t mask = (cnt == 64) ? ~0ULL : ((1ULL << cnt) - 1ULL);
                for (int bit = 0; bit < 14; ++bit) {
                    uint64_t v = 0;
                    for (uint32_t k = 0; k < cnt; ++k) {
                        if (((b0 + k) >> bit) & 1u) v |= (1ULL << k);
                    }
                    w[14 + bit] = v;
                }
                for (const auto& g : c.gates) {
                    w[g.out] = (g.op == 0) ? (w[g.a] & w[g.b]) : (w[g.a] ^ w[g.b]);
                }
                uint64_t exp_bits[14] = {0};
                for (uint32_t k = 0; k < cnt; ++k) {
                    uint32_t b = b0 + k;
                    uint32_t exp;
                    if (mode == 0) exp = (a + b) % Q;
                    else if (mode == 1) exp = (a + Q - b) % Q;
                    else exp = (a * b) % Q;
                    for (int bit = 0; bit < 14; ++bit) {
                        if ((exp >> bit) & 1u) exp_bits[bit] |= (1ULL << k);
                    }
                }
                uint64_t diff = 0;
                for (int bit = 0; bit < 14; ++bit) {
                    diff |= ((w[c.y_idx[bit]] ^ exp_bits[bit]) & mask);
                }
                if (diff) {
                    errors.fetch_add(1, std::memory_order_relaxed);
                    return;
                }
            }
        }
    };
    std::vector<std::thread> ts;
    for (int t = 0; t < n_threads; ++t) ts.emplace_back(worker, t);
    for (auto& th : ts) th.join();
    return errors.load() == 0;
}

bool verify_modred28_exhaustive(const Circuit& c, int n_threads) {
    std::atomic<uint64_t> errors{0};
    const uint64_t total = (uint64_t)MAX_P + 1ULL;
    const uint64_t batches = (total + 63ULL) / 64ULL;
    auto worker = [&](int tid) {
        std::vector<uint64_t> w(c.n_wires, 0);
        for (uint64_t bi = tid; bi < batches; bi += n_threads) {
            if (errors.load(std::memory_order_relaxed)) return;
            uint64_t p0 = bi * 64ULL;
            uint32_t cnt = (p0 + 64ULL <= total) ? 64u : (uint32_t)(total - p0);
            uint64_t mask = (cnt == 64) ? ~0ULL : ((1ULL << cnt) - 1ULL);
            // Low 6 bits are constant patterns 0..63; bits 6..27 are broadcast from p0!
            // Since p0 is a multiple of 64, (p0 + k) >> 6 == p0 >> 6 for all k in 0..63!
            static constexpr uint64_t low_pat[6] = {
                0xAAAAAAAAAAAAAAAAULL,
                0xCCCCCCCCCCCCCCCCULL,
                0xF0F0F0F0F0F0F0F0ULL,
                0xFF00FF00FF00FF00ULL,
                0xFFFF0000FFFF0000ULL,
                0xFFFFFFFF00000000ULL,
            };
            for (int bit = 0; bit < 6; ++bit) w[bit] = low_pat[bit];
            uint32_t hi = (uint32_t)(p0 >> 6);
            for (int bit = 6; bit < 28; ++bit) {
                w[bit] = ((hi >> (bit - 6)) & 1u) ? ~0ULL : 0ULL;
            }
            for (const auto& g : c.gates) {
                w[g.out] = (g.op == 0) ? (w[g.a] & w[g.b]) : (w[g.a] ^ w[g.b]);
            }
            uint64_t exp_bits[14] = {0};
            uint32_t r = (uint32_t)(p0 % Q);
            for (uint32_t k = 0; k < cnt; ++k) {
                for (int bit = 0; bit < 14; ++bit) {
                    if ((r >> bit) & 1u) exp_bits[bit] |= (1ULL << k);
                }
                if (++r == Q) r = 0;
            }
            uint64_t diff = 0;
            for (int bit = 0; bit < 14; ++bit) {
                diff |= ((w[c.y_idx[bit]] ^ exp_bits[bit]) & mask);
            }
            if (diff) {
                errors.fetch_add(1, std::memory_order_relaxed);
                return;
            }
        }
    };
    std::vector<std::thread> ts;
    for (int t = 0; t < n_threads; ++t) ts.emplace_back(worker, t);
    for (auto& th : ts) th.join();
    return errors.load() == 0;
}

bool verify_ntt_random(const Circuit& c, bool is_gs, uint64_t n_vecs, int n_threads) {
    std::atomic<uint64_t> errors{0};
    uint64_t batches = (n_vecs + 63ULL) / 64ULL;
    auto worker = [&](int tid) {
        std::vector<uint64_t> w(c.n_wires, 0);
        uint64_t st = 0x9e3779b97f4a7c15ULL ^ (uint64_t)(tid + 1) * 0xbf58476d1ce4e5b9ULL;
        auto next64 = [&]() {
            st += 0x9e3779b97f4a7c15ULL;
            uint64_t z = st;
            z = (z ^ (z >> 30)) * 0xbf58476d1ce4e5b9ULL;
            z = (z ^ (z >> 27)) * 0x94d049bb133111ebULL;
            return z ^ (z >> 31);
        };
        for (uint64_t bi = tid; bi < batches; bi += n_threads) {
            if (errors.load(std::memory_order_relaxed)) return;
            uint32_t av[64], bv[64], zv[64];
            for (int k = 0; k < 64; ++k) {
                av[k] = (uint32_t)(next64() % Q);
                bv[k] = (uint32_t)(next64() % Q);
                zv[k] = (uint32_t)(next64() % Q);
            }
            for (int bit = 0; bit < 14; ++bit) {
                uint64_t va = 0, vb = 0, vz = 0;
                for (int k = 0; k < 64; ++k) {
                    if ((av[k] >> bit) & 1u) va |= (1ULL << k);
                    if ((bv[k] >> bit) & 1u) vb |= (1ULL << k);
                    if ((zv[k] >> bit) & 1u) vz |= (1ULL << k);
                }
                w[bit] = va;
                w[14 + bit] = vb;
                w[28 + bit] = vz;
            }
            for (const auto& g : c.gates) {
                w[g.out] = (g.op == 0) ? (w[g.a] & w[g.b]) : (w[g.a] ^ w[g.b]);
            }
            uint64_t exp_bits[28] = {0};
            for (int k = 0; k < 64; ++k) {
                uint32_t o0, o1;
                if (!is_gs) {
                    uint32_t t = (bv[k] * zv[k]) % Q;
                    o0 = (av[k] + t) % Q;
                    o1 = (av[k] + Q - t) % Q;
                } else {
                    o0 = ((av[k] + bv[k]) * HALF_Q) % Q;
                    uint32_t d = ((av[k] + Q - bv[k]) * HALF_Q) % Q;
                    o1 = (d * zv[k]) % Q;
                }
                for (int bit = 0; bit < 14; ++bit) {
                    if ((o0 >> bit) & 1u) exp_bits[bit] |= (1ULL << k);
                    if ((o1 >> bit) & 1u) exp_bits[14 + bit] |= (1ULL << k);
                }
            }
            uint64_t diff = 0;
            for (int bit = 0; bit < 28; ++bit) diff |= (w[c.y_idx[bit]] ^ exp_bits[bit]);
            if (diff) {
                errors.fetch_add(1, std::memory_order_relaxed);
                return;
            }
        }
    };
    std::vector<std::thread> ts;
    for (int t = 0; t < n_threads; ++t) ts.emplace_back(worker, t);
    for (auto& th : ts) th.join();
    return errors.load() == 0;
}

int main(int argc, char** argv) {
    namespace fs = std::filesystem;
    std::string dir = (argc >= 2) ? argv[1] : "circuits";
    int n_threads = (argc >= 3) ? std::atoi(argv[2]) : (int)std::max(1u, std::min(8u, std::thread::hardware_concurrency()));

    std::vector<std::pair<std::string, std::string>> jobs;
    if (fs::exists(dir) && fs::is_directory(dir)) {
        std::vector<std::string> names;
        for (const auto& entry : fs::directory_iterator(dir)) {
            if (entry.is_regular_file() && entry.path().extension() == ".slp") {
                names.push_back(entry.path().filename().string());
            }
        }
        std::sort(names.begin(), names.end());
        for (const auto& fn : names) {
            if (fn.rfind("fndsa_modadd_", 0) == 0) jobs.emplace_back("modadd", fn);
            else if (fn.rfind("fndsa_modsub_", 0) == 0) jobs.emplace_back("modsub", fn);
            else if (fn.rfind("fndsa_modmul_", 0) == 0) jobs.emplace_back("modmul", fn);
            else if (fn.rfind("fndsa_modred28_", 0) == 0) jobs.emplace_back("modred28", fn);
            else if (fn.rfind("fndsa_ntt_ct_", 0) == 0) jobs.emplace_back("ntt_ct", fn);
            else if (fn.rfind("fndsa_ntt_gs_", 0) == 0) jobs.emplace_back("ntt_gs", fn);
        }
    }
    if (jobs.empty()) {
        std::cerr << "No matching FN-DSA circuits found in " << dir << "\n";
        return 1;
    }

    for (const auto& [prim, fname] : jobs) {
        auto t0 = std::chrono::steady_clock::now();
        Circuit c = load_slp(dir + "/" + fname);
        bool ok = false;
        std::string desc;
        if (prim == "modadd") { ok = verify_2input_exhaustive(c, 0, n_threads); desc = "EXHAUSTIVE 151,019,521/151,019,521 (12289^2)"; }
        else if (prim == "modsub") { ok = verify_2input_exhaustive(c, 1, n_threads); desc = "EXHAUSTIVE 151,019,521/151,019,521 (12289^2)"; }
        else if (prim == "modmul") { ok = verify_2input_exhaustive(c, 2, n_threads); desc = "EXHAUSTIVE 151,019,521/151,019,521 (12289^2)"; }
        else if (prim == "modred28") { ok = verify_modred28_exhaustive(c, n_threads); desc = "EXHAUSTIVE 150,994,945/150,994,945 ([0..12288^2])"; }
        else if (prim == "ntt_ct") { ok = verify_ntt_random(c, false, 1048576ULL, n_threads); desc = "1,048,576 random vecs"; }
        else if (prim == "ntt_gs") { ok = verify_ntt_random(c, true, 1048576ULL, n_threads); desc = "1,048,576 random vecs"; }
        else continue;
        double sec = std::chrono::duration<double>(std::chrono::steady_clock::now() - t0).count();
        std::printf("%-52s : %s (%s) [%.2fs]\n", fname.c_str(), ok ? "PASS" : "FAIL", desc.c_str(), sec);
        if (!ok) return 2;
    }
    std::printf("[VERIFY PASS] All %zu multi-input FN-DSA circuits verified (151,019,521 exhaustive 12289^2 + 150,994,945 exhaustive modred28 + 1,048,576 NTT).\n", jobs.size());
    return 0;
}
