#!/usr/bin/env python3
import argparse, json, re, socket

def send(sock, value): sock.sendall((json.dumps(value, ensure_ascii=False) + "\n").encode())
def show_state(state):
    print(f"\nTurno {state['turno']} | Poções: {state['pocoes_restantes']}")
    for label in ("jogador", "cpu"):
        print(label.upper() + ": " + " | ".join(f"{'*' if p['ativo'] else ' '} {p['nome']} {p['hp']}/{p['hp_maximo']}" for p in state[label]))

def run(host, port, trainer):
    with socket.create_connection((host, port)) as sock, sock.makefile("r", encoding="utf-8") as incoming:
        msg = json.loads(incoming.readline()); catalog = msg["pokemon"]
        print("\nCATÁLOGO")
        for i, p in enumerate(catalog, 1): print(f"{i}. {p['nome']} ({p['tipo']}, HP {p['hp_maximo']})")
        while True:
            try: chosen = [int(x) - 1 for x in re.split(r"[,;\\\s]+", input("Escolha 3 números distintos: ").strip()) if x]
            except ValueError: chosen = []
            if len(chosen) == 3 and len(set(chosen)) == 3 and all(0 <= i < len(catalog) for i in chosen): break
            print("Escolha inválida.")
        send(sock, {"tipo":"equipe", "treinador":trainer, "equipe":[catalog[i]["nome"] for i in chosen]})
        while True:
            msg = json.loads(incoming.readline())
            if msg["tipo"] == "erro": print("Erro:", msg["mensagem"]); continue
            if msg["tipo"] == "equipe_aceita": print("Equipe aceita!"); show_state(msg["estado"]); continue
            if msg["tipo"] == "seu_turno":
                state = msg["estado"]; show_state(state)
                active = next(p for p in state["jogador"] if p["ativo"])
                print("\n1-4: golpe | 5: trocar | 6: poção")
                while True:
                    choice = input("Ação: ").strip()
                    try:
                        number = int(choice)
                        if 1 <= number <= 4: action = {"tipo":"atacar", "golpe":number}
                        elif number == 5:
                            target = int(input("Número do Pokémon vivo: ")); action = {"tipo":"trocar", "pokemon":target}
                        elif number == 6: action = {"tipo":"pocao"}
                        else: raise ValueError
                        send(sock, action); break
                    except ValueError: print("Ação inválida.")
            elif msg["tipo"] == "resumo":
                print("\n--- RESUMO ---"); [print(log) for log in msg["logs"]]; show_state(msg["estado"])
            elif msg["tipo"] == "fim":
                print(f"\n[{msg['resultado']}] após {msg['turnos']} turnos"); show_state(msg["placar"]); break

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Cliente da Arena Pokemon")
    parser.add_argument("--host", default=None); parser.add_argument("--port", type=int, default=None); parser.add_argument("--treinador", default=None)
    args = parser.parse_args()
    host = args.host or input("IP do servidor [127.0.0.1]: ").strip() or "127.0.0.1"
    port = args.port or int(input("Porta [5000]: ").strip() or "5000")
    trainer = args.treinador or input("Nome do Treinador: ").strip() or "Treinador"
    try:
        run(host, port, trainer)
    except ConnectionRefusedError:
        print(f"Não foi possível conectar a {host}:{port}. Inicie o servidor primeiro e confirme IP/porta.")
    except ConnectionError as exc:
        print(f"Conexão encerrada: {exc}")
