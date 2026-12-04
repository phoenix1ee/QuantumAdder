import cirq
import numpy as np

#function to create the adder circuit with arbitrary input bit width
def create_adder(input_bitwidth:int):
    """
    input_bitwidth: the bit width of the integer A and B, assume the same width
    """
    n=input_bitwidth
    c = cirq.Circuit()

    # x0 as a, x1 as bit b, use x2 as bit c (carry)
    A = [cirq.NamedQubit(f"a{i}") for i in range(n)]
    B = [cirq.NamedQubit(f"b{i}") for i in range(n)]
    c0 = cirq.NamedQubit("c0")
    z = cirq.NamedQubit("z")

    All_moment = []

    #for i = 0 to n-1, append a CNOT(ai,bi)
    All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[i], B[i]) for i in range(n) ]))
    #MAJ
    All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[0], c0)]))
    if n==1:
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(c0,B[0],A[0])]))
    elif n==2:
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[1], A[0])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(c0,B[0],A[0])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[0],B[1],A[1])]))
    elif n>2:
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[1], A[0])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(c0,B[0],A[0]),
                                    cirq.X.controlled(control_values=[1])(A[2],A[1])]))
        for i in range(3,n,1):
            All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[i-3],B[i-2],A[i-2]),
                                        cirq.X.controlled(control_values=[1])(A[i],A[i-1])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[n-3],B[n-2],A[n-2])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[n-2],B[n-1],A[n-1])]))

    #CNOT and UMA
    #for i = 0 to n-1, append a NOT(bi), also append CNOT(a_(n-1),z)
    All_moment.append(cirq.Moment([cirq.X(B[i]) for i in range(n)]+[cirq.X.controlled(control_values=[1])(A[n-1],z)]))
    #for i=0, append CNOT(c0,b0)  i = 1 to n-1, append a CNOT(ai-1,bi)
    All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[i-1], B[i]) for i in range(1,n)]+
                                [cirq.X.controlled(control_values=[1])(c0,B[0])]))
    #UMA
    if n==1:
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(c0,B[0],A[0])]))
        All_moment.append(cirq.Moment([cirq.X(B[0])]))
    elif n==2:
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[0],B[1],A[1])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(c0,B[0],A[0])]+[cirq.X(B[1])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[1], A[0])]+[cirq.X(B[0])]))
    elif n==3:
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[1],B[2],A[2])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[0],B[1],A[1])]+[cirq.X(B[2])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(c0,B[0],A[0])]+
                                    [cirq.X(B[1])]+
                                    [cirq.X.controlled(control_values=[1])(A[2],A[1])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[1], A[0])]+[cirq.X(B[0])]))
    elif n>3:
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[n-2],B[n-1],A[n-1])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[n-3],B[n-2],A[n-2])]+[cirq.X(B[n-1])]))
        for i in range(n-1,2,-1):
            All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(A[i-3],B[i-2],A[i-2])]+
                                            [cirq.X(B[i-1])]+
                                            [cirq.X.controlled(control_values=[1])(A[i],A[i-1])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1,1])(c0,B[0],A[0])]+
                                    [cirq.X(B[1])]+
                                    [cirq.X.controlled(control_values=[1])(A[2],A[1])]))
        All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[1], A[0])]+[cirq.X(B[0])]))

    All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[0], c0)]))
    All_moment.append(cirq.Moment([cirq.X.controlled(control_values=[1])(A[i], B[i]) for i in range(n) ]))

    for m in All_moment:
        c.append(m)

    #create a print order for qubits
    print_order = [c0]
    for i in range(n):
        print_order+=[B[i],A[i]]
    print_order+=[z]
    #create a state order for simulation and easy input
    state_order=list(reversed(A))+list(reversed(B))+[c0,z]

    return c,print_order,state_order
#function to create input state from input integers
def create_input_abcz(bit_width,a,b,c,z):
    #convert to fixed width bin str and concat
    s = format(a, f'0{bit_width}b') + format(b, f'0{bit_width}b')+ format(c, f'0{1}b')+ format(z, f'0{1}b')
    return s
#function to convert output state back to int
def extract_output_abcz(state_vector,bit_width):
    a = int(state_vector[1:bit_width+1],2)
    b = int(state_vector[bit_width+1:2*bit_width+1],2)
    c = int(state_vector[-3:-2],2)
    z = int(state_vector[-2:-1],2)
    return a,b,c,z