
# Input file for example of free decay Mass Spring Damper System
trick.TMM_reduced_checkpoint(0)
dyn_integloop.getIntegrator(trick.Runge_Kutta_4, 2)

trick.var_allow_connections()
trick.var_resolve_hostname()

# Record the simulation state as CSV.
drg = trick.DRAscii("osc")
drg.set_cycle(0.005)
drg.set_freq(trick.DR_Always)

#drg.add_variable("sys.exec.out.time")
drg.add_variable("dyn.osc.x_m")
drg.add_variable("dyn.osc.v_mps")
drg.add_variable("dyn.osc.a_mps2")
drg.add_variable("dyn.osc.force_n")
drg.add_variable("dyn.osc.energy_j")
drg.add_variable("dyn.osc.omega_n_radps")
drg.add_variable("dyn.osc.zeta")
drg.add_variable("dyn.osc.omega_d_radps")

trick.add_data_record_group(drg)


# Model Parameters
dyn.osc.mass_kg = 1.0 
dyn.osc.spring_n_per_m = 25.0
dyn.osc.damping_n_s_per_m = 1.0

# Initial Conditions
dyn.osc.x_m = 0.10
dyn.osc.v_mps = 0.0
dyn.osc.force_n = 0.0

# Run for 10 seconds.
trick.stop(10.0)
