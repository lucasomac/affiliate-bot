"""
Ponto de entrada para execução do ‘bot’.

Uso:
    python run.py

Em produção (cloud), aponte o comando de start para este arquivo:
    CMD ["python", "run.py"] # Dockerfile
    startCommand: python run.py # Railway / Render
"""
from bot.main import main

if __name__ == "__main__":
    main()
