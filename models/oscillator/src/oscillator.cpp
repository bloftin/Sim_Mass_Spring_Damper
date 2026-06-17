/*************************************************************************
Copyright (C) 2026 Ben Loftin

Author: Ben Loftin

This file is licensed under the GNU General Public License version 3.
You may redistribute and/or modify it under the terms of the GPLv3.

SPDX-License-Identifier: GPL-3.0-only
**************************************************************************/

/********************************* TRICK HEADER *******************************
PURPOSE: ( Simulate a Mass Spring Damper System )
LIBRARY DEPENDENCY:
    ((oscillator.o))
*******************************************************************************/
#include "../include/oscillator.hh"
#include <iostream>
#include <cmath>


int Oscillator::default_data() {

    x_m = 0.1;                      /* m     x position */ 
    v_mps = 0.0;                    /* m/s   x velocity */
    a_mps2 = 0.0;                   /* m/s2  x acceleration  */
    mass_kg = 1.0;                  /* kg    Mass */
    force_n = 0.0;                  /* N     External Force */                   
    damping_n_s_per_m = 1.0;        /* N s/m Damping coefficient */
    spring_n_per_m = 25.0;          /* N/m   Spring stiffness */
    
    return (0);
}

int Oscillator::state_init() {
    if (mass_kg <= 0.0) {
        mass_kg = 1.0;
    }
    if (spring_n_per_m < 0.0) {
        spring_n_per_m = 0.0;
    }
    if (damping_n_s_per_m < 0.0) {
        damping_n_s_per_m = 0.0;
    }
    
    recompute_outputs();

    return (0);
}

int Oscillator::state_deriv() {

   // m*xddot + c*xdot + k*x = u

   // calculate the state derivatives
   x_dot_mps = v_mps;
   v_dot_mps2 = (force_n - damping_n_s_per_m*v_mps - spring_n_per_m * x_m  ) / mass_kg;

   return(0);
}

int Oscillator::recompute_outputs() {
    spring_force_n = -spring_n_per_m * x_m;
    damping_force_n = -damping_n_s_per_m * v_mps;
    a_mps2 = (force_n + spring_force_n + damping_force_n) / mass_kg;

    omega_n_radps = (mass_kg > 0.0) ? std::sqrt(spring_n_per_m / mass_kg) : 0.0;
    zeta = (spring_n_per_m > 0.0 && mass_kg > 0.0)
        ? damping_n_s_per_m / (2.0 * std::sqrt(spring_n_per_m * mass_kg))
        : 0.0;

    omega_d_radps = (zeta < 1.0) ? omega_n_radps * std::sqrt(1.0 - zeta*zeta) : 0.0;

    energy_j = 0.5 * mass_kg * v_mps * v_mps + 0.5 * spring_n_per_m * x_m * x_m;

    return 0;

}

#include "sim_services/Integrator/include/integrator_c_intf.h"
int Oscillator::state_integ() {

   int integration_step;
   load_state( &x_m, &v_mps, (double*)0);
   load_deriv ( &x_dot_mps, &v_dot_mps2, (double*)0);
   integration_step = integrate();
   unload_state( &x_m, &v_mps, (double*)0);

   return(integration_step);
}
