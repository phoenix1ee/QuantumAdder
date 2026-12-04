from cuccaro_arithmetic import create_adder, create_input_abcz, extract_output_abcz
import cirq
#set the input params
n=3
input_a = 3
input_b = 2
c = 0
z = 0
#create circuit and input vector
adder_circuit,print_order,state_order = create_adder(n)
input_state = create_input_abcz(n,input_a,input_b,c,z)
print(adder_circuit.to_text_diagram(qubit_order=print_order))
#simulate and output
s=cirq.Simulator()
results = s.simulate(adder_circuit, qubit_order=state_order, initial_state=int(input_state,2))
output_a,output_s,output_c,output_z = extract_output_abcz(results.dirac_notation(),n)
print(f'simulate circuit with input: A:{input_a}, B:{input_b}, c:{c}, z:{z} output:{output_a,output_s,output_c,output_z}')