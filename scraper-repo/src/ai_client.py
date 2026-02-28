import requests
import json


def send_hand_flop_to_qwen3(
    hand, flop, ai_endpoint="http://localhost:8000/v1/chat/completions"
):
    """
    Envía la mano y el flop como solicitud a la IA Qwen3 en el contenedor Docker.

    Args:
        hand (list): Lista de strings con las cartas de la mano (ej. ["12.0", "11.2"])
        flop (list): Lista de strings con las cartas del flop (ej. ["10.1", "9.3", "8.0"])
        ai_endpoint (str): URL del endpoint de la IA (por defecto localhost:8000)

    Returns:
        dict: Respuesta de la IA o error
    """
    try:
        # Formatear las cartas para el prompt
        hand_str = ", ".join(hand) if hand else "No hand"
        flop_str = ", ".join(flop) if flop else "No flop"

        # Crear el prompt para la IA
        prompt = f"""
        Eres un jugador de poker profesional segun la mano tienes que decidir como jugarla contra que rangos de manos vas a luchar
        y que estrategia estarias dispuesto a tomar.
        Primera parte: 0 es 2 y 12 es AS.
        Segunda parte: 0 trebol, 1 diamantes, 2 corazones, 3 picas.
        Separado por .
        Analiza esta mano de poker:
        Mano: {hand_str}
        Flop: {flop_str}

        ¿Cuál es la mejor acción recomendada? Proporciona un análisis breve.
        """

        print("Prompt: " + prompt)

        # Preparar la solicitud para la IA
        payload = {
            "model": "qwen3",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 500,
            "temperature": 0.7,
        }

        # Enviar la solicitud
        headers = {"Content-Type": "application/json"}
        response = requests.post(ai_endpoint, json=payload, headers=headers, timeout=30)

        if response.status_code == 200:
            result = response.json()
            ai_response = (
                result.get("choices", [{}])[0]
                .get("message", {})
                .get("content", "No response")
            )
            return {
                "success": True,
                "ai_response": ai_response,
                "hand": hand_str,
                "flop": flop_str,
            }
        else:
            return {
                "success": False,
                "error": f"HTTP {response.status_code}: {response.text}",
                "hand": hand_str,
                "flop": flop_str,
            }

    except requests.exceptions.RequestException as e:
        return {
            "success": False,
            "error": f"Request error: {str(e)}",
            "hand": hand_str if "hand_str" in locals() else str(hand),
            "flop": flop_str if "flop_str" in locals() else str(flop),
        }
    except Exception as e:
        return {
            "success": False,
            "error": f"Unexpected error: {str(e)}",
            "hand": str(hand),
            "flop": str(flop),
        }
