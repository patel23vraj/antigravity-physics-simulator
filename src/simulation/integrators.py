"""Numerical integration schemes for physics simulation."""

import numpy as np
from typing import Callable, Tuple
from abc import ABC, abstractmethod

class Integrator(ABC):
    """Base class for numerical integrators."""
    
    @abstractmethod
    def step(self, state: np.ndarray, derivatives: Callable, dt: float) -> np.ndarray:
        """Advance state by one timestep."""
        pass

class EulerIntegrator(Integrator):
    """Simple Euler integrator (first-order)."""
    
    def step(self, state: np.ndarray, derivatives: Callable, dt: float) -> np.ndarray:
        """y_new = y + dt * f(y)"""
        dydt = derivatives(state)
        return state + dt * dydt

class RK4Integrator(Integrator):
    """4th-order Runge-Kutta integrator."""
    
    def step(self, state: np.ndarray, derivatives: Callable, dt: float) -> np.ndarray:
        """
        4th-order Runge-Kutta:
        k1 = f(t, y)
        k2 = f(t + dt/2, y + dt*k1/2)
        k3 = f(t + dt/2, y + dt*k2/2)
        k4 = f(t + dt, y + dt*k3)
        y_new = y + dt*(k1 + 2*k2 + 2*k3 + k4)/6
        """
        k1 = derivatives(state)
        k2 = derivatives(state + dt * k1 / 2)
        k3 = derivatives(state + dt * k2 / 2)
        k4 = derivatives(state + dt * k3)
        
        return state + dt * (k1 + 2*k2 + 2*k3 + k4) / 6

class VerletIntegrator(Integrator):
    """Velocity Verlet integrator (symplectic)."""
    
    def __init__(self):
        self.previous_acceleration = None
    
    def step(self, state: np.ndarray, derivatives: Callable, dt: float) -> np.ndarray:
        """
        Velocity Verlet for second-order ODEs:
        x(t+dt) = x(t) + v(t)*dt + a(t)*dt²/2
        v(t+dt) = v(t) + [a(t) + a(t+dt)]*dt/2
        """
        n_bodies = len(state) // 6  # 3 pos + 3 vel per body
        
        positions = state[:3*n_bodies].reshape(n_bodies, 3)
        velocities = state[3*n_bodies:].reshape(n_bodies, 3)
        
        # Get current acceleration
        current_accel = derivatives(state)[3*n_bodies:].reshape(n_bodies, 3)
        
        # Update positions
        new_positions = positions + velocities * dt + 0.5 * current_accel * dt**2
        
        # Create temporary state for new acceleration calculation
        temp_state = np.concatenate([new_positions.flatten(), velocities.flatten()])
        new_accel = derivatives(temp_state)[3*n_bodies:].reshape(n_bodies, 3)
        
        # Update velocities
        new_velocities = velocities + 0.5 * (current_accel + new_accel) * dt
        
        return np.concatenate([new_positions.flatten(), new_velocities.flatten()])

class LeapfrogIntegrator(Integrator):
    """Leapfrog integrator (kick-drift-kick)."""
    
    def __init__(self):
        self.half_step_velocity = None
        self.first_step = True
    
    def step(self, state: np.ndarray, derivatives: Callable, dt: float) -> np.ndarray:
        """
        Leapfrog (kick-drift-kick):
        v(t+dt/2) = v(t) + a(t)*dt/2
        x(t+dt) = x(t) + v(t+dt/2)*dt
        v(t+dt) = v(t+dt/2) + a(t+dt)*dt/2
        """
        n_bodies = len(state) // 6
        
        positions = state[:3*n_bodies].reshape(n_bodies, 3)
        velocities = state[3*n_bodies:].reshape(n_bodies, 3)
        
        # Get current acceleration
        current_accel = derivatives(state)[3*n_bodies:].reshape(n_bodies, 3)
        
        if self.first_step:
            # Initialize half-step velocity
            self.half_step_velocity = velocities + 0.5 * current_accel * dt
            self.first_step = False
        
        # Drift: update positions
        new_positions = positions + self.half_step_velocity * dt
        
        # Get new acceleration
        temp_state = np.concatenate([new_positions.flatten(), velocities.flatten()])
        new_accel = derivatives(temp_state)[3*n_bodies:].reshape(n_bodies, 3)
        
        # Kick: update velocities
        new_velocities = self.half_step_velocity + 0.5 * new_accel * dt
        self.half_step_velocity = new_velocities + 0.5 * new_accel * dt
        
        return np.concatenate([new_positions.flatten(), new_velocities.flatten()])

class AdaptiveRK45(Integrator):
    """Runge-Kutta-Fehlberg with adaptive step size."""
    
    def __init__(self, tolerance: float = 1e-6, max_step: float = 1.0, min_step: float = 1e-10):
        self.tolerance = tolerance
        self.max_step = max_step
        self.min_step = min_step
        self.current_dt = None
    
    def step(self, state: np.ndarray, derivatives: Callable, dt: float) -> np.ndarray:
        """RK45 with error estimation and step size control."""
        if self.current_dt is None:
            self.current_dt = dt
        
        # RK45 coefficients
        a = np.array([0, 1/4, 3/8, 12/13, 1, 1/2])
        b = np.array([
            [0, 0, 0, 0, 0, 0],
            [1/4, 0, 0, 0, 0, 0],
            [3/32, 9/32, 0, 0, 0, 0],
            [1932/2197, -7200/2197, 7296/2197, 0, 0, 0],
            [439/216, -8, 3680/513, -845/4104, 0, 0],
            [-8/27, 2, -3544/2565, 1859/4104, -11/40, 0]
        ])
        
        # 4th order weights
        c4 = np.array([25/216, 0, 1408/2565, 2197/4104, -1/5, 0])
        # 5th order weights
        c5 = np.array([16/135, 0, 6656/12825, 28561/56430, -9/50, 2/55])
        
        while True:
            # Compute k values
            k = np.zeros((6, len(state)))
            k[0] = derivatives(state)
            
            for i in range(1, 6):
                y_temp = state + self.current_dt * np.sum(b[i, :i, np.newaxis] * k[:i], axis=0)
                k[i] = derivatives(y_temp)
            
            # 4th and 5th order solutions
            y4 = state + self.current_dt * np.sum(c4[:, np.newaxis] * k, axis=0)
            y5 = state + self.current_dt * np.sum(c5[:, np.newaxis] * k, axis=0)
            
            # Error estimate
            error = np.max(np.abs(y5 - y4))
            
            if error <= self.tolerance or self.current_dt <= self.min_step:
                # Accept step
                if error > 0:
                    # Adjust step size for next iteration
                    self.current_dt = min(self.current_dt * (self.tolerance / error)**0.2, self.max_step)
                return y5
            else:
                # Reject step, reduce step size
                self.current_dt = max(self.current_dt * (self.tolerance / error)**0.25, self.min_step)

def create_integrator(name: str, **kwargs) -> Integrator:
    """Factory function to create integrators."""
    integrators = {
        'euler': EulerIntegrator,
        'rk4': RK4Integrator,
        'verlet': VerletIntegrator,
        'leapfrog': LeapfrogIntegrator,
        'adaptive': AdaptiveRK45
    }
    
    if name.lower() not in integrators:
        raise ValueError(f"Unknown integrator: {name}. Available: {list(integrators.keys())}")
    
    return integrators[name.lower()](**kwargs)