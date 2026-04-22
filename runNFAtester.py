

import re


# Team members:
# Edy Nieto 11902300
# Patrick Sykes 
# Kouassi Moh
# Shalom-Emmanuel David



def parse_file(filename):
    try:
        with open(filename, "r", encoding="utf-8") as file:
            content = file.read()
    except OSError as error:
        raise ValueError(f"Could not open input file: {filename}") from error

    # Remove whitespace so the tuple structure is easier to parse.
    content = re.sub(r"\s+", "", content)

    # Split the file into the alpha tuple and the beta tuple.
    split_index = content.rfind("),(")
    if split_index == -1:
        raise ValueError("Malformed file: expected alpha and beta tuples.")

    alpha_text = content[1:split_index + 1]
    beta_tuple_text = content[split_index + 2:-1]

    alpha_parts = split_top_level(alpha_text[1:-1])
    if len(alpha_parts) != 5:
        raise ValueError("Malformed file: alpha tuple is incomplete.")

    sigma = tuple(alpha_parts[0][1:-1].split(","))
    states = tuple(alpha_parts[1][1:-1].split(","))
    start_state = alpha_parts[2]
    final_states = tuple(alpha_parts[3][1:-1].split(","))

    transition_text = alpha_parts[4][1:-1]
    transitions = []

    for item in split_top_level(transition_text):
        if item == "":
            continue

        source, symbol, target = item[1:-1].split(",")
        transitions.append((source, symbol, target))

    # Parse the optional beta tuple into a list of test strings.
    beta = []
    if beta_tuple_text != "()":
        inside_beta = beta_tuple_text[1:-1]
        if inside_beta != "":
            beta = [string for string in inside_beta.split(",") if string != ""]

    return sigma, states, start_state, final_states, transitions, beta


def split_top_level(text):
    pieces = []
    level = 0
    start_index = 0

    for i, ch in enumerate(text):
        if ch == "(":
            level += 1
        elif ch == ")":
            level -= 1
        elif ch == "," and level == 0:
            pieces.append(text[start_index:i])
            start_index = i + 1

    pieces.append(text[start_index:])
    return pieces


def build_transition_map(transitions):
    transition_map = {}

    for source, symbol, target in transitions:
        key = (source, symbol)

        if key not in transition_map:
            transition_map[key] = []

        transition_map[key].append(target)

    return transition_map


def nfa_accept(start, finals, trans, string):
    stack = [(start, string)]

    while stack:
        current_state, remaining_string = stack.pop()

        # Accept only if the input is fully consumed and the state is final.
        if remaining_string == "":
            if current_state in finals:
                return True
            continue

        current_symbol = remaining_string[0]
        rest_of_string = remaining_string[1:]

        if (current_state, current_symbol) in trans:
            next_states = trans[(current_state, current_symbol)]
            for next_state in next_states:
                stack.append((next_state, rest_of_string))

    return False


def main():
    filename = input("Please input the file name: ")

    try:
        _sigma, _states, start, finals, transitions, beta = parse_file(filename)
    except ValueError as error:
        print(error)
        return

    transition_map = build_transition_map(transitions)

    # If beta contains strings, evaluate all of them and print a tuple result.
    if len(beta) > 0:
        results = []

        for string in beta:
            if nfa_accept(start, finals, transition_map, string):
                results.append("accepted")
            else:
                results.append("rejected")

        print("(" + ", ".join(results) + ")")

    # Otherwise, keep prompting until the user enters a blank string.
    else:
        first_time = True

        while True:
            if first_time:
                string = input("Please input a string: ")
                first_time = False
            else:
                string = input("Please input another string: ")

            if string == "":
                print("Bye bye.")
                break

            if nfa_accept(start, finals, transition_map, string):
                print("Accepted.")
            else:
                print("Rejected.")


if __name__ == "__main__":
    main()