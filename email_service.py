def send_result_email(to_email, user_name, score, total):
    """
    Simulates sending an email.
    In a real application, this would use smtplib to send an actual email.
    """
    print(f"--- EMAIL SIMULATION ---")
    print(f"To: {to_email}")
    print(f"Subject: Resultado do Treinamento Gleca")
    print(f"Body:")
    print(f"Olá {user_name},")
    print(f"Você completou o módulo de treinamento.")
    print(f"Sua pontuação foi: {score}/{total}")
    print(f"Parabéns pelo empenho!")
    print(f"------------------------")
