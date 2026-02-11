// Minimal runner (no test logic inside generated code)
#include <fstream>
#include <iostream>
#include <string>
#include <sstream>
#include "vehicle_config.hpp"

static std::string q(const std::string& s) { return std::string("\"") + s + "\""; }

static std::string to_json() {
    const auto &cfg = vehcfg::VEHICLE_CONFIG;
    std::ostringstream o;
    o.setf(std::ios::fixed); o.precision(6);
    o << "{\n";
    o << "  " << q("variantId")    << ": " << q(cfg.variantId) << ",\n";
    o << "  " << q("speedLimiter") << ": " << cfg.speedLimiter << ",\n";
    o << "  " << q("camera")       << ": {\n";
    o << "    " << q("fx") << ": " << cfg.camera.fx << ",\n";
    o << "    " << q("fy") << ": " << cfg.camera.fy << ",\n";
    o << "    " << q("cx") << ": " << cfg.camera.cx << ",\n";
    o << "    " << q("cy") << ": " << cfg.camera.cy << "\n";
    o << "  },\n";
    o << "  " << q("features") << ": {\n";
    o << "    " << q("sportMode")  << ": " << (cfg.features.sportMode? "true":"false") << ",\n";
    o << "    " << q("laneAssist") << ": " << (cfg.features.laneAssist? "true":"false") << ",\n";
    o << "    " << q("autoPark")   << ": " << (cfg.features.autoPark? "true":"false") << "\n";
    o << "  }\n";
    o << "}\n";
    return o.str();
}

int main(int argc, char** argv) {
    std::string outPath = "-";
    for (int i=1;i<argc;i++) {
        std::string a = argv[i];
        if (a == "--out" && i+1<argc) outPath = argv[++i];
    }
    std::string json = to_json();
    if (outPath == "-") { std::cout << json; return 0; }
    std::ofstream f(outPath); f << json; f.close();
    return 0;
}