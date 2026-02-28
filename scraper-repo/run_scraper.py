import time
# Quitamos las importaciones de selenium que no se usan con Playwright
from src import Browser
from src.findHtml.poker_finder import process_players_in_chunks
from src.findHtml.flop_finder import get_flop
from src.findHtml.myhand.get_hand import get_hand
from src.hand_evaluator import evaluar_mano
from src.ai_client import send_hand_flop_to_qwen3

URL = "https://app.apuestasroyal.com/poker-live"


def main():
    try:
        with Browser() as page:
            print("Navegador creado exitosamente.")
            print(f"Navegando a: {URL}")
            # En Playwright es goto, no get
            page.goto(URL, wait_until="load")
            print(f"Página abierta: {URL}")

            time.sleep(10)

            print("Procesando barras de jugadores...")
            while True:
                try:
                    # Detectar el frame adecuado para el juego
                    target = page
                    for frame in page.frames:
                        if any(k in frame.url.lower() for k in ["poker-live", "game", "app3.php", "redirect=poker", "poker"]):
                            target = frame
                            break

                    players = process_players_in_chunks(page)
                    flop = get_flop(target)
                    
                    if players:
                        target_name = "DavidV"
                        # get_hand ya ha sido refactorizado a Playwright
                        hand = get_hand(target, target_name)
                    else:
                        hand = ["No players", "No players"]
                    
                    print(f"Flop: {flop}")
                    print(f"Hand: {hand}")

                    # Evaluar la mano con treys si hay mano válida
                    if hand and len(hand) == 2 and hand[0] not in ["No players", "Unknown", "No hay mano"]:
                        result = evaluar_mano(hand, flop)
                        if "error" in result:
                            print(f"Error evaluando mano: {result['error']}")
                        else:
                            print(
                                f"[{result['stage']}] Puntuación: {result['score']}, Clase: {result['hand_class']}"
                            )
                            if isinstance(result["probabilities"], dict):
                                print(
                                    f"Probabilidades: Ganar {result['probabilities']['win']}, Empatar {result['probabilities']['tie']}, Perder {result['probabilities']['loss']}"
                                )
                            else:
                                print(result["probabilities"])

                            # Enviar mano y flop a la IA Qwen3
                            ai_result = send_hand_flop_to_qwen3(hand, flop)
                            if ai_result["success"]:
                                print(f"IA Qwen3 respuesta: {ai_result['ai_response']}")
                            else:
                                print(f"Error con IA: {ai_result['error']}")

                    time.sleep(3)
                except Exception as e:
                    print(f"Error durante el escaneo: {e}")
                    time.sleep(5)

    except Exception as e:
        print(f"Error al crear el navegador o navegar: {e}")


if __name__ == "__main__":
    main()
