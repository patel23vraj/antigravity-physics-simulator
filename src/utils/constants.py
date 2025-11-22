"""Physical constants and unit conversions."""

import numpy as np

# Fundamental constants (SI units)
G = 6.67430e-11  # Gravitational constant (m³/kg/s²)
c = 299792458    # Speed of light (m/s)
h = 6.62607015e-34  # Planck constant (J⋅s)
hbar = h / (2 * np.pi)  # Reduced Planck constant
k_B = 1.380649e-23  # Boltzmann constant (J/K)

# Astronomical constants
M_sun = 1.98847e30  # Solar mass (kg)
M_earth = 5.97219e24  # Earth mass (kg)
M_moon = 7.342e22   # Moon mass (kg)
R_earth = 6.371e6   # Earth radius (m)
AU = 1.495978707e11  # Astronomical unit (m)

# Conversion factors
YEAR = 365.25 * 24 * 3600  # Seconds in a year
PARSEC = 3.0857e16  # Parsec in meters
LIGHT_YEAR = c * YEAR  # Light year in meters

# Simulation defaults
DEFAULT_G = G
DEFAULT_C = c
SOFTENING_LENGTH = 1e-10  # Default softening parameter (m)