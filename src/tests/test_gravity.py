"""Test gravitational physics calculations."""

import pytest
import numpy as np
from ..physics.gravity_engine import GravityEngine, Body
from ..utils.constants import G

class TestGravityEngine:
    """Test the gravity engine functionality."""
    
    def setup_method(self):
        """Setup for each test."""
        self.engine = GravityEngine(G=1.0)  # Use G=1 for simple calculations
    
    def test_two_body_force(self):
        """Test force calculation between two bodies."""
        # Add two bodies
        body1 = self.engine.add_body(mass=1.0, position=np.array([0, 0, 0]), 
                                    velocity=np.zeros(3))
        body2 = self.engine.add_body(mass=1.0, position=np.array([1, 0, 0]), 
                                    velocity=np.zeros(3))
        
        # Calculate force
        force = self.engine.compute_force(body1, body2, mode='newtonian')
        
        # Expected: F = G*m1*m2/r² = 1*1*1/1² = 1 N in +x direction
        expected_force = np.array([1.0, 0.0, 0.0])
        np.testing.assert_allclose(force, expected_force, rtol=1e-10)
    
    def test_inverse_square_law(self):
        """Test that force follows inverse square law."""
        body1 = self.engine.add_body(mass=1.0, position=np.array([0, 0, 0]), 
                                    velocity=np.zeros(3))
        
        distances = [1.0, 2.0, 4.0]
        forces = []
        
        for d in distances:
            body2 = Body(mass=1.0, position=np.array([d, 0, 0]), 
                        velocity=np.zeros(3))
            force = self.engine.compute_force(body1, body2, mode='newtonian')
            forces.append(np.linalg.norm(force))
        
        # Force should scale as 1/r²
        expected_ratios = [1.0, 0.25, 0.0625]  # 1/1², 1/2², 1/4²
        actual_ratios = [f / forces[0] for f in forces]
        
        np.testing.assert_allclose(actual_ratios, expected_ratios, rtol=1e-10)
    
    def test_negative_mass_force(self):
        """Test force calculation with negative mass."""
        # Positive and negative mass
        body1 = self.engine.add_body(mass=1.0, position=np.array([0, 0, 0]), 
                                    velocity=np.zeros(3))
        body2 = self.engine.add_body(mass=-1.0, position=np.array([1, 0, 0]), 
                                    velocity=np.zeros(3))
        
        # Force on positive mass from negative mass (should be repulsive)
        force_on_pos = self.engine.compute_force(body1, body2, mode='negative_mass')
        
        # Force on negative mass from positive mass (should be attractive in direction)
        force_on_neg = self.engine.compute_force(body2, body1, mode='negative_mass')
        
        # Both forces should point in +x direction (runaway motion)
        assert force_on_pos[0] < 0  # Repulsive for positive mass
        assert force_on_neg[0] > 0  # Attractive direction for negative mass
        
        # Magnitudes should be equal
        np.testing.assert_allclose(np.abs(force_on_pos[0]), np.abs(force_on_neg[0]))
    
    def test_energy_conservation_two_body(self):
        """Test energy conservation in two-body system."""
        # Setup circular orbit
        body1 = self.engine.add_body(mass=1.0, position=np.array([0, 0, 0]), 
                                    velocity=np.zeros(3))
        body2 = self.engine.add_body(mass=1.0, position=np.array([1, 0, 0]), 
                                    velocity=np.array([0, 1, 0]))
        
        initial_energy = self.engine.compute_total_energy()
        
        # Simulate for several steps
        from ..simulation.integrators import VerletIntegrator
        integrator = VerletIntegrator()
        dt = 0.01
        
        for _ in range(100):
            state = self.engine.get_state_vector()
            
            def derivatives(s):
                self.engine.set_state_vector(s)
                accelerations = self.engine.compute_accelerations('newtonian')
                n_bodies = len(self.engine.bodies)
                velocities = s[3*n_bodies:].reshape(n_bodies, 3)
                return np.concatenate([velocities.flatten(), accelerations.flatten()])
            
            new_state = integrator.step(state, derivatives, dt)
            self.engine.set_state_vector(new_state)
        
        final_energy = self.engine.compute_total_energy()
        
        # Energy should be conserved to high precision
        energy_drift = abs(final_energy['total'] - initial_energy['total'])
        relative_drift = energy_drift / abs(initial_energy['total'])
        
        assert relative_drift < 1e-6, f"Energy drift too large: {relative_drift}"
    
    def test_center_of_mass_conservation(self):
        """Test center of mass conservation."""
        # Add multiple bodies
        self.engine.add_body(mass=1.0, position=np.array([1, 0, 0]), 
                            velocity=np.array([0, 1, 0]))
        self.engine.add_body(mass=2.0, position=np.array([-1, 0, 0]), 
                            velocity=np.array([0, -0.5, 0]))
        
        initial_com_pos, initial_com_vel = self.engine.compute_center_of_mass()
        
        # Simulate
        from ..simulation.integrators import RK4Integrator
        integrator = RK4Integrator()
        dt = 0.01
        
        for _ in range(50):
            state = self.engine.get_state_vector()
            
            def derivatives(s):
                self.engine.set_state_vector(s)
                accelerations = self.engine.compute_accelerations('newtonian')
                n_bodies = len(self.engine.bodies)
                velocities = s[3*n_bodies:].reshape(n_bodies, 3)
                return np.concatenate([velocities.flatten(), accelerations.flatten()])
            
            new_state = integrator.step(state, derivatives, dt)
            self.engine.set_state_vector(new_state)
        
        final_com_pos, final_com_vel = self.engine.compute_center_of_mass()
        
        # COM velocity should be conserved
        np.testing.assert_allclose(initial_com_vel, final_com_vel, rtol=1e-6)
        
        # COM position should move linearly
        expected_com_pos = initial_com_pos + initial_com_vel * (50 * dt)
        np.testing.assert_allclose(final_com_pos, expected_com_pos, rtol=1e-6)
    
    def test_angular_momentum_conservation(self):
        """Test angular momentum conservation."""
        # Setup system with initial angular momentum
        self.engine.add_body(mass=1.0, position=np.array([1, 0, 0]), 
                            velocity=np.array([0, 1, 0]))
        self.engine.add_body(mass=1.0, position=np.array([-1, 0, 0]), 
                            velocity=np.array([0, -1, 0]))
        
        initial_L = self.engine.compute_angular_momentum()
        
        # Simulate
        from ..simulation.integrators import VerletIntegrator
        integrator = VerletIntegrator()
        dt = 0.01
        
        for _ in range(100):
            state = self.engine.get_state_vector()
            
            def derivatives(s):
                self.engine.set_state_vector(s)
                accelerations = self.engine.compute_accelerations('newtonian')
                n_bodies = len(self.engine.bodies)
                velocities = s[3*n_bodies:].reshape(n_bodies, 3)
                return np.concatenate([velocities.flatten(), accelerations.flatten()])
            
            new_state = integrator.step(state, derivatives, dt)
            self.engine.set_state_vector(new_state)
        
        final_L = self.engine.compute_angular_momentum()
        
        # Angular momentum should be conserved
        np.testing.assert_allclose(initial_L, final_L, rtol=1e-6)
    
    def test_softening_parameter(self):
        """Test softening parameter prevents singularities."""
        engine_soft = GravityEngine(G=1.0, softening=0.1)
        
        # Place bodies very close together
        body1 = engine_soft.add_body(mass=1.0, position=np.array([0, 0, 0]), 
                                    velocity=np.zeros(3))
        body2 = engine_soft.add_body(mass=1.0, position=np.array([1e-10, 0, 0]), 
                                    velocity=np.zeros(3))
        
        # Force should be finite due to softening
        force = engine_soft.compute_force(body1, body2, mode='newtonian')
        
        assert np.isfinite(force).all(), "Force should be finite with softening"
        assert np.linalg.norm(force) < 1e10, "Force should not be extremely large"