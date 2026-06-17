/*************************************************************************
Copyright (C) 2026 Ben Loftin

Author: Ben Loftin

This file is licensed under the GNU General Public License version 3.
You may redistribute and/or modify it under the terms of the GPLv3.

SPDX-License-Identifier: GPL-3.0-only
**************************************************************************/

/*************************************************************************
PURPOSE: (Mass Spring Damper Object Structure)
LIBRARY DEPENDENCIES:
    (
     (oscillator/src/oscillator.o)
    )

**************************************************************************/

#ifndef _oscillator_hh_
#define _oscillator_hh_
#include "sim_services/Integrator/include/regula_falsi.h"

class Oscillator {

    public:
        // States
        double x_m {0.0};                 /* m     x position: displacement */
        double v_mps {0.0};               /* m/s   x velocity */

        // State derivatives
        double x_dot_mps {0.0};           /* m/s   derivative of position state -> x velocity */
        double v_dot_mps2 {0.0};          /* m/s2  derivative of velocity state -> x acceleration */
        
        // Commanded input force 
        double force_n {0.0};                   /* N     External Force u(t) */
        
        // Configuration / parameters
        double mass_kg {1.0};                    /* kg    Mass: m*/
        double spring_n_per_m {25.0};            /* N/m   Spring stiffness: k */   
        double damping_n_s_per_m {1.0};          /* N s/m Damping coefficient: c */
        
        // Derived outputs
        double a_mps2 {0.0};              /* m/s2 x acceleration */
        double omega_n_radps {0.0};       /* rad/s  Nartural Frequency */
        double zeta {0.0};                /* --  Damping ratio */
        double omega_d_radps {0.0};       /* rad/s damped natural frequency */
        double energy_j {0.0};            /* J     total mechanical energy */
        double spring_force_n {0.0};      /* N     spring force */
        double damping_force_n {0.0};     /* N     damping force */

        REGULA_FALSI rf ;

        int default_data();
        int state_init();
        int state_deriv();
        int state_integ();
        int recompute_outputs();

};

#endif
