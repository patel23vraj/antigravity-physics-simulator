#!/bin/bash

# Antigravity Physics Simulator - Automated Demo Script
# This script runs through the key demonstrations automatically

echo "=========================================="
echo "Antigravity Physics Simulator Demo"
echo "=========================================="

# Check if we're in the right directory
if [ ! -f "requirements.txt" ]; then
    echo "Error: Please run this script from the project root directory"
    exit 1
fi

# Check Python installation
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is required but not installed"
    exit 1
fi

echo "Checking dependencies..."

# Check if virtual environment exists, create if not
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -q -r requirements.txt

# Create output directories
mkdir -p outputs/plots
mkdir -p outputs/animations
mkdir -p data/outputs

echo ""
echo "=========================================="
echo "Demo 1: Running Negative Mass Runaway Pair"
echo "=========================================="

python scripts/run_experiments.py \
    --scenario negative_mass_runaway \
    --integrator verlet \
    --output outputs/animations/runaway_pair.gif

echo ""
echo "Demo 1 Complete! Check outputs/animations/runaway_pair.gif"
echo ""

echo "=========================================="
echo "Demo 2: Figure-Eight Orbit (3-Body Problem)"
echo "=========================================="

python scripts/run_experiments.py \
    --scenario figure_eight \
    --integrator verlet \
    --output outputs/animations/figure_eight.gif

echo ""
echo "Demo 2 Complete! Check outputs/animations/figure_eight.gif"
echo ""

echo "=========================================="
echo "Demo 3: Solar System Simulation"
echo "=========================================="

python scripts/run_experiments.py \
    --scenario solar_system \
    --duration 7776000 \
    --dt 86400 \
    --integrator verlet \
    --output outputs/animations/solar_system.gif

echo ""
echo "Demo 3 Complete! Check outputs/animations/solar_system.gif"
echo ""

echo "=========================================="
echo "Demo 4: Running Physics Tests"
echo "=========================================="

echo "Testing gravity engine..."
python -m pytest src/tests/test_gravity.py -v

echo ""
echo "Testing negative mass physics..."
python -m pytest src/tests/test_negative_mass.py -v

echo ""
echo "=========================================="
echo "Demo 5: Interactive Simulation Instructions"
echo "=========================================="

echo ""
echo "To run the interactive simulation, use:"
echo "  python src/interactive/pygame_sim.py"
echo ""
echo "Controls:"
echo "  Left Click:  Add positive mass (blue)"
echo "  Right Click: Add negative mass (red)"
echo "  Drag:        Set initial velocity"
echo "  SPACE:       Pause/Resume"
echo "  G:           Switch gravity mode"
echo "  R:           Reset simulation"
echo "  ESC:         Quit"
echo ""

echo "=========================================="
echo "Demo Complete!"
echo "=========================================="

echo ""
echo "Generated files:"
echo "  - outputs/animations/runaway_pair.gif"
echo "  - outputs/animations/figure_eight.gif"
echo "  - outputs/animations/solar_system.gif"
echo "  - outputs/plots/ (analysis plots)"
echo ""

echo "Next steps:"
echo "1. View the generated animations"
echo "2. Run: python src/interactive/pygame_sim.py"
echo "3. Explore different scenarios in config/scenarios.yaml"
echo "4. Read README.md for detailed physics explanations"
echo ""

echo "For warp drive visualization (requires additional setup):"
echo "  python -c \"from src.physics.warp_drive import AlcubierreDrive; print('Warp drive module loaded successfully')\""
echo ""

# Deactivate virtual environment
deactivate

echo "Demo script completed successfully!"