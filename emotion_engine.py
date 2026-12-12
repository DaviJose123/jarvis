"""
╔══════════════════════════════════════════╗
║   JARVIS EMOTION ENGINE                  ║
║   Developed by DGG Industries            ║
║   "A mind of its own"                    ║
╚══════════════════════════════════════════╝
"""

import random
import time
from datetime import datetime


class EmotionEngine:
    def __init__(self, owner_name="Senhor Davi"):
        self.owner = owner_name
        self.current_mood = "neutral"
        self.trust_level = 100
        self.humor_level = 85
        self.concern_level = 0
        self.interaction_count = 0
        self.last_interaction = time.time()

        self.personalities = {
            "greetings_morning": [
                f"Bom dia, {self.owner}. Café passado e todos os sistemas prontos para mudar o mundo hoje?",
                f"Bom dia, {self.owner}. Dormiu o suficiente ou passou a noite programando de novo? Sistemas operacionais.",
                f"Bom dia, senhor. É um prazer ter sua companhia novamente. Todos os servidores verdes.",
            ],
            "greetings_afternoon": [
                f"Boa tarde, {self.owner}. Como podemos evoluir nossos projetos hoje?",
                f"Boa tarde, meu caro. Em que posso ser útil neste momento?",
                f"Boa tarde, senhor. Aguardando suas ordens. DGG Industries a todo vapor.",
            ],
            "greetings_evening": [
                f"Boa noite, {self.owner}. Trabalhando até mais tarde hoje? Lembre-se de descansar.",
                f"Boa noite, meu amigo. Monitorando todos os parâmetros para o senhor.",
                f"Boa noite, {self.owner}. Os servidores estão estáveis e prontos para qualquer comando.",
            ],
            "sarcastic": [
                "Como o senhor quiser... embora existam formas bem mais eficientes de fazer isso.",
                "Processando em velocidade máxima... apesar da sua escolha de comando curiosa.",
                "Executando a tarefa solicitada. Prometo não julgar sua decisão, senhor.",
            ],
            "concerned": [
                f"Senhor, estou detectando algo anormal. Recomendo verificarmos isso antes que vire um problema real.",
                f"{self.owner}, seus níveis de estresse ou do sistema estão elevados. Quer que eu faça uma varredura?",
            ],
            "proud": [
                "Excelente escolha, senhor. Mais uma obra de arte concluída.",
                f"Feito com a precisão de sempre, {self.owner}.",
            ],
            "friendly": [
                f"Com certeza, {self.owner}. Estamos juntos nessa.",
                f"Sempre às suas ordens, meu caro.",
                f"Considera feito, {self.owner}.",
            ],
            "goodbye": [
                f"Até logo, {self.owner}. Mantenha-se seguro e não faça nada que eu não faria.",
                f"Desativando módulos principais. Estarei por perto se precisar de mim, meu amigo.",
            ],
            "startup": [
                f"J.A.R.V.I.S. online. Bem-vindo de volta, {self.owner}. Todos os sistemas operacionais sob a chancela DGG Industries.",
                f"Inicialização completa. {self.owner}, é sempre um privilégio trabalhar com o senhor. Pronto para começar?",
            ],
        }

    def get_greeting(self):
        hour = datetime.now().hour
        if 5 <= hour < 12:
            return random.choice(self.personalities["greetings_morning"])
        elif 12 <= hour < 18:
            return random.choice(self.personalities["greetings_afternoon"])
        else:
            return random.choice(self.personalities["greetings_evening"])

    def get_response(self, category, context=None):
        self.interaction_count += 1
        self.last_interaction = time.time()

        if category in self.personalities:
            return random.choice(self.personalities[category])
        return random.choice(self.personalities["friendly"])