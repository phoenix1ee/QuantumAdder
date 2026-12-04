from cuccaro_arithmetic import create_adder, create_input_abcz, extract_output_abcz
import cirq
#set the input params
n=4
input_a = 15
input_b = 5
c = 0
z = 0
#create an addition circuit and input vector
sub_circuit,print_order,state_order = create_adder(n)
input_state = create_input_abcz(n,input_a,input_b,c,z)
#insert an additional time slice of X gate in front of B
#and use X gate to set c0 to 1
sub_circuit.insert(0,cirq.Moment([cirq.X(state_order[n:2*n][i]) for i in range(n)]+[cirq.X(state_order[2*n])]))
print(sub_circuit.to_text_diagram(qubit_order=print_order))
#simulate and output
s=cirq.Simulator()
results = s.simulate(sub_circuit, qubit_order=state_order, initial_state=int(input_state,2))
output_a,output_s,output_c,output_z = extract_output_abcz(results.dirac_notation(),n)
print(f'simulate circuit with input: A:{input_a}, B:{input_b}, c:{c}, z:{z} output:{output_a,output_s,output_c,output_z}')