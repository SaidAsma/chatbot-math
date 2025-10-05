from flask import Flask, request, jsonify, render_template  # type: ignore
from sympy import sympify, symbols, Eq, solve, simplify  # type: ignore
import re
import json

app = Flask(__name__)

# Fonction pour charger les données mathématiques
def load_math_data(filename):
    data = []
    with open(filename, 'r') as f:
        for line in f:
            data.append(json.loads(line))
    return data

# Charger les données JSONL
math_data = load_math_data('equation_gpt_train_math.jsonl')

# Fonction pour trouver une réponse basée sur la question
def find_answer(question):
    for entry in math_data:
        if question.lower() in entry['prompt'].lower():
            return entry['completion']
    return None

# Fonction pour nettoyer l'expression mathématique
def clean_math_expression(expression):
    expression = expression.strip()  # Supprimer les espaces inutiles
    expression = re.sub(r'\s+', ' ', expression)  # Remplacer les espaces multiples par un seul espace
    # Autoriser les chiffres, lettres, opérateurs, parenthèses et égalités
    expression = re.sub(r'[^0-9a-zA-Z+\-*/().^= ]', '', expression)
    expression = expression.replace('^', '**')  # Convertir l'exponentiation pour Python
    # Ajouter '*' pour les multiplications implicites (2x, 2(x), ou ax -> 2*x, 2*(x), a*x)
    expression = re.sub(r'(\d)([a-zA-Z(])', r'\1*\2', expression)  # 2x ou 2(x -> 2*x ou 2*(x)
    expression = re.sub(r'([a-zA-Z)])(\d)', r'\1*\2', expression)  # x2 ou )2 -> x*2 ou )*2
    return expression

# Fonction pour résoudre une équation avec variables et retourner une solution simplifiée
def solve_equation(expression):
    variables = list(set(re.findall(r'[a-zA-Z]', expression)))
    symbols_list = symbols(variables)  # Créer des symboles pour les variables

    try:
        if '=' in expression:
            left_side, right_side = expression.split('=')
            left_side = clean_math_expression(left_side)
            right_side = clean_math_expression(right_side)

            eq = Eq(sympify(left_side), sympify(right_side))
            solutions = solve(eq, symbols_list)

            if solutions:
                # Simplifier les solutions et vérifier leur validité
                simplified_solutions = []
                for sol in solutions:
                    # Si la solution est complexe, on garde uniquement la partie réelle si la partie imaginaire est nulle
                    if hasattr(sol, 'as_real_imag'):
                        real, imag = sol.as_real_imag()
                        if imag == 0:
                            simplified_solutions.append(real.evalf())
                    else:
                        simplified_solutions.append(sol)

                return f"The solution(s) to the equation '{expression}' is: {simplified_solutions}"
            else:
                return "No solution found."
        else:
            polynomial = sympify(expression)
            solutions = solve(polynomial, symbols_list)

            if solutions:
                simplified_solutions = []
                for sol in solutions:
                    if hasattr(sol, 'as_real_imag'):
                        real, imag = sol.as_real_imag()
                        if imag == 0:
                            simplified_solutions.append(real.evalf())
                    else:
                        simplified_solutions.append(sol)

                return f"The roots of the polynomial '{expression}' are: {simplified_solutions}"
            else:
                return "No roots found."
    except Exception as e:
        return f"Error: {str(e)}"

# Fonction pour résoudre un système d'équations
def solve_system_of_equations(equations):
    try:
        equations_list = [clean_math_expression(eq) for eq in equations.split(',')]
        parsed_equations = []

        variables = set()
        for eq in equations_list:
            left_side, right_side = eq.split('=')
            parsed_equations.append(Eq(sympify(left_side), sympify(right_side)))
            variables.update(re.findall(r'[a-zA-Z]', eq))

        symbols_list = symbols(list(variables))
        solutions = solve(parsed_equations, symbols_list)

        if solutions:
            return f"The solution(s) to the system of equations is: {solutions}"
        else:
            return "No solution found for the system."
    except Exception as e:
        return f"Error solving system of equations: {str(e)}"

# Fonction pour résoudre des opérations simples
def solve_simple_expression(expression):
    try:
        result = simplify(sympify(expression))
        return f"The result of {expression} is: {result}"
    except Exception as e:
        return f"Error with simple expression: {str(e)}"

# Page principale pour le chatbot
@app.route('/')
def home():
    return render_template('index.html')

# Endpoint pour les calculs mathématiques
@app.route('/math', methods=['POST'])
def math_solver():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({'error': 'Message is required'}), 400

    cleaned_message = clean_math_expression(user_message)

    answer = find_answer(cleaned_message)

    if answer:
        response = {'message': f"The answer to your question is:\n{answer}", 'solution': answer}
    else:
        if ',' in cleaned_message or '\n' in cleaned_message:
            result = solve_system_of_equations(cleaned_message)
        elif '=' in cleaned_message:
            result = solve_equation(cleaned_message)
        else:
            if cleaned_message.startswith('+') or cleaned_message.startswith('-'):
                cleaned_message = '0' + cleaned_message
            result = solve_simple_expression(cleaned_message)

        response = {'message': result, 'solution': result}

    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True, port=5001)


# def detect_intent(user_message):
#     doc = nlp(user_message.lower())  # Analyse du message avec SpaCy
#     if any(token.lemma_ in ['solve', 'calculate', 'compute'] for token in doc):
#         if '=' in user_message:
#             return "solve_equation"  # Résolution d'équation
#         elif ',' in user_message or '\n' in user_message:
#             return "solve_system"  # Résolution d'un système
#         else:
#             return "simple_expression"  # Calcul simple
#     elif "simplify" in user_message or "factorize" in user_message:
#         return "simplify_expression"  # Simplification ou factorisation
#     else:
#         return "find_answer"  # Recherche d'une réponse dans les données


# @app.route('/math', methods=['POST'])
# def math_solver():
#     user_message = request.json.get('message')
#     if not user_message:
#         return jsonify({'error': 'Message is required'}), 400

#     # Détecter l'intention utilisateur avec NLP
#     intent = detect_intent(user_message)

#     if intent == "find_answer":
#         answer = find_answer(user_message)
#         response = {'message': f"The answer to your question is:\n{answer}", 'solution': answer} if answer else {'message': "No answer found in dataset."}
#     elif intent == "solve_equation":
#         result = solve_equation(user_message)
#         response = {'message': result, 'solution': result}
#     elif intent == "solve_system":
#         result = solve_system_of_equations(user_message)
#         response = {'message': result, 'solution': result}
#     elif intent == "simplify_expression":
#         result = solve_simple_expression(user_message)
#         response = {'message': result, 'solution': result}
#     else:
#         response = {'message': "Unable to process your request. Please try again."}

#     return jsonify(response)
