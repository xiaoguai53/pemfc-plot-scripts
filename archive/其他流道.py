import matplotlib.pyplot as plt
import numpy as np

current_density = np.array([0, 0.1, 0.25, 0.5, 0.75, 1, 1.2, 1.4, 1.6, 1.8])
voltage_narrow_rect = np.array([1, 0.92, 0.85, 0.755, 0.69, 0.64, 0.605, 0.57, 0.52, 0.44])
voltage_wide_rect = np.array([1, 0.918, 0.845, 0.755, 0.675, 0.62, 0.58, 0.535, 0.47, 0.37])
voltage_base_trap = np.array([1, 0.923, 0.858, 0.772, 0.71, 0.668, 0.638, 0.608, 0.578, 0.545])
voltage_narrow_deep_trap = np.array([1, 0.925, 0.862, 0.778, 0.718, 0.678, 0.65, 0.622, 0.594, 0.563])
voltage_wide_shallow_trap = np.array([1, 0.921, 0.854, 0.768, 0.705, 0.662, 0.632, 0.602, 0.572, 0.538])
voltage_symmetric_trap = np.array([1, 0.922, 0.856, 0.77, 0.708, 0.665, 0.635, 0.605, 0.575, 0.542])

plt.figure(figsize=(10, 6))
plt.plot(current_density, voltage_narrow_rect, 'c--s', label='Rectangular-Narrow (0.7×0.7mm)', linewidth=2)
plt.plot(current_density, voltage_wide_rect, 'b-o', label='Rectangular-Wide (1.2×1.5mm)', linewidth=2)
plt.plot(current_density, voltage_base_trap, 'g-^', label='Trapezoidal-Base (0.9/1.1×1.0mm)', linewidth=2)
plt.plot(current_density, voltage_narrow_deep_trap, 'r-d', label='Trapezoidal-Narrow-Deep (0.7/0.9×1.2mm)', linewidth=2)
plt.plot(current_density, voltage_wide_shallow_trap, 'm-*', label='Trapezoidal-Wide-Shallow (1.1/1.3×0.8mm)', linewidth=2)
plt.plot(current_density, voltage_symmetric_trap, 'k--+', label='Trapezoidal-Symmetric (1.0/1.0×1.0mm)', linewidth=2)

plt.xlabel('Current Density (A/cm²)')
plt.ylabel('Voltage (V)')
plt.title('Polarization Curves: Rectangular vs Trapezoidal Channel Designs')
plt.legend()
#plt.grid(False)
#plt.grid(True, linestyle='--', alpha=0.7)
plt.ylim(0.3, 1.05)
plt.xlim(0, 1.9)
plt.show()


