
// Auto-generated application header (no test logic)
#pragma once
#include <string>
#include <cstdint>

namespace vehcfg {

struct Camera {
  double fx;
  double fy;
  double cx;
  double cy;
};

struct Features {
  bool sportMode;
  bool laneAssist;
  bool autoPark;
};

struct VehicleConfig {
  std::string variantId;
  int speedLimiter;
  Camera camera;
  Features features;
};

extern const VehicleConfig VEHICLE_CONFIG; // provided in .cpp

} // namespace vehcfg
