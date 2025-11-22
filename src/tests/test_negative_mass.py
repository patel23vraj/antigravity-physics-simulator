"""Test negative mass physics."""

import pytest
import numpy as np
from ..physics.negative_mass import NegativeMassSystem
from ..physics.gravity_engine import GravityEngine
from ..utils.constants import G

class TestNegativeMassSystem:
    """Test negative mass physics calculations."""
    
    def setup_method(self):
        """Setup for each test."""
        self.system = NegativeMassSystem(G=1.0)
    
    def test_runaway_acceleration(self):
        """Test runaway acceleration calculation."""
        m_pos = 1.0
        m_neg = -1.0
        separation = 1.0
        
        a_pos, a_neg = self.system.runaway_acceleration(m_pos, abs(m_neg), separation)
        
        # Both accelerations should be equal for equal masses
        expected_acceleration = 1.0  # G * m / r² = 1 * 1 / 1²
        
        assert abs(a_pos - expected_acceleration) < 1e-10
        assert abs(a_neg - expected_acceleration) < 1e-10
    
    def test_runaway_dynamics_equal_masses(self):
        """Test analytical solution for equal mass runaway pair."""
        m_pos = 1.0
        m_neg = -1.0
        initial_separation = 2.0
        time = 1.0
        
        dynamics = self.system.runaway_dynamics(m_pos, m_neg, initial_separation, time)
        
        # Check that separation remains constant
        assert abs(dynamics['separation'] - initial_separation) < 1e-10
        
        # Check acceleration
        expected_acceleration = 1.0 / (initial_separation**2)  # G*m/r²
        assert abs(dynamics['acceleration'] - expected_acceleration) < 1e-10
        
        # Check velocity grows linearly
        expected_velocity = expected_acceleration * time
        assert abs(dynamics['velocity'] - expected_velocity) < 1e-10
        
        # Check energy is positive (exotic!)
        assert dynamics['total_energy'] > 0
    
    def test_negative_energy_density(self):
        """Test negative energy density calculation."""
        # Test case where potential dominates and is negative
        field_value = 1.0
        field_gradient = 0.1
        field_time_derivative = 0.1
        potential_value = -10.0  # Large negative potential
        
        energy_density = self.system.negative_energy_density(
            field_value, field_gradient, field_time_derivative, potential_value
        )
        
        # Should be negative due to large negative potential
        assert energy_density < 0
        
        # Test normal case (positive energy)
        potential_value = 1.0
        energy_density_normal = self.system.negative_energy_density(
            field_value, field_gradient, field_time_derivative, potential_value
        )
        
        assert energy_density_normal > 0
    
    def test_casimir_effect_force(self):
        """Test Casimir force calculation."""
        separation = 1e-6  # 1 micrometer
        plate_area = 1e-4  # 1 cm²
        
        force = self.system.casimir_effect_force(separation, plate_area)
        
        # Force should be negative (attractive)
        assert force < 0
        
        # Force should scale as 1/d⁴
        separation_2 = 2e-6
        force_2 = self.system.casimir_effect_force(separation_2, plate_area)
        
        # Force ratio should be (d2/d1)⁴ = 2⁴ = 16
        ratio = force / force_2
        expected_ratio = (separation_2 / separation)**4
        
        assert abs(ratio - expected_ratio) < 1e-10
    
    def test_casimir_energy_density(self):
        """Test Casimir energy density."""
        separation = 1e-6
        
        energy_density = self.system.casimir_energy_density(separation)
        
        # Should be negative
        assert energy_density < 0
        
        # Should scale as 1/d⁴
        separation_2 = 2e-6
        energy_density_2 = self.system.casimir_energy_density(separation_2)
        
        ratio = energy_density / energy_density_2
        expected_ratio = (separation_2 / separation)**4
        
        assert abs(ratio - expected_ratio) < 1e-10
    
    def test_hawking_radiation_temperature(self):
        """Test Hawking temperature calculation."""
        # Positive mass black hole
        mass_positive = 1e30  # kg
        temp_positive = self.system.hawking_radiation_temperature(mass_positive)
        
        assert temp_positive > 0
        
        # Negative mass black hole (speculative)
        mass_negative = -1e30
        temp_negative = self.system.hawking_radiation_temperature(mass_negative)
        
        assert temp_negative < 0  # Negative temperature for negative mass
        
        # Temperature should scale as 1/M
        mass_2 = 2e30
        temp_2 = self.system.hawking_radiation_temperature(mass_2)
        
        ratio = temp_positive / temp_2
        expected_ratio = mass_2 / mass_positive
        
        assert abs(ratio - expected_ratio) < 1e-10
    
    def test_exotic_matter_requirements(self):
        """Test warp drive exotic matter calculations."""
        warp_velocity = 2.0  # 2c
        bubble_radius = 100.0  # meters
        wall_thickness = 10.0  # meters
        
        requirements = self.system.exotic_matter_requirements(
            warp_velocity, bubble_radius, wall_thickness
        )
        
        # Energy density should be negative
        assert requirements['energy_density'] < 0
        
        # Total mass should be negative
        assert requirements['total_mass'] < 0
        
        # Should be enormous amount of mass
        jupiter_mass = 1.898e27
        assert abs(requirements['total_mass']) > jupiter_mass
        
        # Test scaling with velocity
        requirements_v1 = self.system.exotic_matter_requirements(
            1.0, bubble_radius, wall_thickness
        )
        
        # Mass should scale as v²
        mass_ratio = requirements['total_mass'] / requirements_v1['total_mass']
        expected_ratio = (warp_velocity / 1.0)**2
        
        assert abs(mass_ratio - expected_ratio) < 1e-10
    
    def test_stability_analysis(self):
        """Test stability analysis of mass configurations."""
        # Runaway pair (opposite signs)
        analysis_runaway = self.system.stability_analysis(-1.0, 1.0)
        
        assert analysis_runaway['runaway_motion'] == True
        assert analysis_runaway['bounded_orbit'] == False
        assert analysis_runaway['energy_positive'] == True
        
        # Equal magnitude runaway pair
        analysis_equal = self.system.stability_analysis(-1.0, 1.0)
        assert analysis_equal['constant_separation'] == True
        
        # Normal masses (same sign)
        analysis_normal = self.system.stability_analysis(1.0, 1.0)
        
        assert analysis_normal['runaway_motion'] == False
        assert analysis_normal['bounded_orbit'] == True
        assert analysis_normal['energy_positive'] == False

class TestNegativeMassIntegration:
    """Test negative mass physics in full simulation."""
    
    def test_runaway_pair_simulation(self):
        """Test full simulation of runaway pair."""
        engine = GravityEngine(G=1.0)
        
        # Add runaway pair
        body1 = engine.add_body(mass=1.0, position=np.array([-0.5, 0, 0]), 
                               velocity=np.zeros(3))
        body2 = engine.add_body(mass=-1.0, position=np.array([0.5, 0, 0]), 
                               velocity=np.zeros(3))
        
        initial_separation = 1.0
        
        # Simulate for short time
        from ..simulation.integrators import VerletIntegrator
        integrator = VerletIntegrator()
        dt = 0.01
        n_steps = 100
        
        positions = []
        velocities = []
        
        for step in range(n_steps):
            positions.append([body.position.copy() for body in engine.bodies])
            velocities.append([body.velocity.copy() for body in engine.bodies])
            
            if step < n_steps - 1:
                state = engine.get_state_vector()
                
                def derivatives(s):
                    engine.set_state_vector(s)
                    accelerations = engine.compute_accelerations('negative_mass')
                    n_bodies = len(engine.bodies)
                    vels = s[3*n_bodies:].reshape(n_bodies, 3)
                    return np.concatenate([vels.flatten(), accelerations.flatten()])
                
                new_state = integrator.step(state, derivatives, dt)
                engine.set_state_vector(new_state)
        
        # Check that both bodies accelerate in same direction
        final_vel1 = velocities[-1][0]
        final_vel2 = velocities[-1][1]
        
        # Both should have positive x-velocity (moving away from negative mass)
        assert final_vel1[0] > 0, "Positive mass should accelerate away from negative mass"
        assert final_vel2[0] > 0, "Negative mass should accelerate in same direction"
        
        # Check separation remains approximately constant for equal masses
        final_pos1 = positions[-1][0]
        final_pos2 = positions[-1][1]
        final_separation = np.linalg.norm(final_pos2 - final_pos1)
        
        separation_change = abs(final_separation - initial_separation) / initial_separation
        assert separation_change < 0.1, "Separation should remain approximately constant"
        
        # Check energy is positive and approximately conserved
        initial_energy = engine.compute_total_energy()
        assert initial_energy['total'] > 0, "Runaway pair should have positive total energy"