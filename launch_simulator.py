#!/usr/bin/env python3
"""Interactive launcher for the Antigravity Physics Simulator."""

import yaml
import subprocess
import sys

def show_menu():
    """Display the main menu with scenario options."""
    
    print("🌌" + "="*60 + "🌌")
    print("    ANTIGRAVITY PHYSICS SIMULATOR")
    print("    Explore Exotic Gravitational Phenomena")
    print("🌌" + "="*60 + "🌌")
    print()
    
    # Load scenarios
    try:
        with open('config/scenarios.yaml', 'r') as f:
            scenarios = yaml.safe_load(f)
    except FileNotFoundError:
        print("❌ Error: config/scenarios.yaml not found")
        return
    
    print("📋 Available Scenarios:")
    print("-" * 40)
    
    scenario_list = []
    for i, (key, config) in enumerate(scenarios['scenarios'].items(), 1):
        scenario_list.append(key)
        
        # Add physics description
        descriptions = {
            'negative_mass_runaway': '🚀 Demonstrates Bondi\'s paradox - both masses accelerate together!',
            'figure_eight': '🎭 Stable 3-body choreography with perfect energy conservation',
            'solar_system': '🌍 Hierarchical gravitational system (Sun-Earth-Moon)',
            'gravitational_billiards': '🎱 Chaotic 3-body dynamics with sensitive dependence'
        }
        
        desc = descriptions.get(key, '⚡ Gravitational physics demonstration')
        
        print(f"{i:2d}. {config['name']}")
        print(f"    {desc}")
        print(f"    Duration: {config['duration']} units, dt: {config['dt']}")
        print()
    
    print("🎮 Additional Options:")
    print(f"{len(scenario_list)+1:2d}. Run Standalone Demo (Simple negative mass demo)")
    print(f"{len(scenario_list)+2:2d}. Exit")
    print()
    
    return scenario_list

def run_choice(choice: int, scenario_list: list):
    """Execute the user's choice."""
    
    if choice <= len(scenario_list):
        scenario_name = scenario_list[choice - 1]
        print(f"🚀 Launching {scenario_name}...")
        print("📊 Running simulation... (close plot window when done)")
        print()
        
        # Run the scenario
        try:
            subprocess.run([sys.executable, 'run_scenario.py', scenario_name], check=True)
        except subprocess.CalledProcessError:
            print("❌ Error running scenario")
        except KeyboardInterrupt:
            print("\n⏹️  Simulation interrupted by user")
    
    elif choice == len(scenario_list) + 1:
        print("🚀 Launching standalone demo...")
        try:
            subprocess.run([sys.executable, 'standalone_demo.py'], check=True)
        except subprocess.CalledProcessError:
            print("❌ Error running standalone demo")
        except KeyboardInterrupt:
            print("\n⏹️  Demo interrupted by user")
    
    elif choice == len(scenario_list) + 2:
        print("👋 Thanks for using the Antigravity Physics Simulator!")
        return False
    
    else:
        print("❌ Invalid choice. Please try again.")
    
    return True

def main():
    """Main interactive loop."""
    
    print("🔧 Checking environment...")
    
    # Check if we're in virtual environment
    try:
        import numpy
        import matplotlib
        import yaml
        print("✅ All dependencies available")
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("💡 Please run: source venv/bin/activate")
        return
    
    print()
    
    while True:
        scenario_list = show_menu()
        if not scenario_list:
            break
        
        try:
            choice = int(input("🎯 Enter your choice (number): "))
            print()
            
            if not run_choice(choice, scenario_list):
                break
                
            input("\n⏸️  Press Enter to return to menu...")
            print("\n" + "="*60 + "\n")
            
        except ValueError:
            print("❌ Please enter a valid number.")
            input("⏸️  Press Enter to continue...")
            print("\n" + "="*60 + "\n")
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break

if __name__ == "__main__":
    main()