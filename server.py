#!/usr/bin/env python3
import argparse, json, random, socket
from pathlib import Path

ROOT = Path(__file__).parent
ELEMENTAL = {"FOGO": "PLANTA", "PLANTA": "AGUA", "AGUA": "FOGO"}

def send(sock, value):
    sock.sendall((json.dumps(value, ensure_ascii=False) + "\n").encode())

def recv(file):
    line = file.readline()
    if not line:
        raise ConnectionError("cliente desconectado")
    return json.loads(line)

def public_pokemon(p, hp=None):
    result = {"nome": p["nome"], "tipo": p["tipo"], "hp_maximo": p["hp_maximo"], "golpes": p["golpes"]}
    if hp is not None: result["hp"] = hp
    return result

def load_catalog():
    with (ROOT / "pokedex.json").open(encoding="utf-8") as f:
        data = json.load(f)
    if len(data) != 10 or any(len(p.get("golpes", [])) != 4 for p in data):
        raise ValueError("pokedex.json deve conter 10 Pokemon com 4 golpes cada")
    return data

class Battle:
    def __init__(self, catalog, player_names, trainer):
        self.catalog = catalog
        by_name = {p["nome"]: p for p in catalog}
        self.player = [{"pokemon": by_name[n], "hp": by_name[n]["hp_maximo"]} for n in player_names]
        cpu_names = random.sample([p["nome"] for p in catalog if p["nome"] not in player_names], 3)
        self.cpu = [{"pokemon": by_name[n], "hp": by_name[n]["hp_maximo"]} for n in cpu_names]
        self.player_active = self.cpu_active = 0
        self.trainer = trainer
        self.turns = 0
        self.potions = 2

    def team_view(self, team, active):
        return [{"nome": x["pokemon"]["nome"], "tipo": x["pokemon"]["tipo"], "hp": x["hp"], "hp_maximo": x["pokemon"]["hp_maximo"], "ativo": i == active} for i, x in enumerate(team)]

    def state(self):
        return {"turno": self.turns, "jogador": self.team_view(self.player, self.player_active), "cpu": self.team_view(self.cpu, self.cpu_active), "pocoes_restantes": self.potions}

    def alive(self, team): return any(x["hp"] > 0 for x in team)
    def next_alive(self, team): return next((i for i, x in enumerate(team) if x["hp"] > 0), None)

    def attack(self, attacker, defender, move_index):
        move = attacker["pokemon"]["golpes"][move_index]
        if random.randint(1, 100) > move["precisao"]:
            return {"golpe": move["nome"], "acertou": False, "dano": 0, "mensagem": "errou"}
        damage = move["dano"]
        a_type, d_type = attacker["pokemon"]["tipo"], defender["pokemon"]["tipo"]
        multiplier = 1.5 if ELEMENTAL.get(a_type) == d_type else (0.5 if ELEMENTAL.get(d_type) == a_type else 1.0)
        damage = int(damage * multiplier)
        defender["hp"] = max(0, defender["hp"] - damage)
        return {"golpe": move["nome"], "acertou": True, "dano": damage, "multiplicador": multiplier, "hp_defensor": defender["hp"]}

    def process(self, action):
        self.turns += 1
        logs = []
        kind = action.get("tipo")
        if kind == "atacar":
            move = action.get("golpe")
            if not isinstance(move, int) or not 1 <= move <= 4: raise ValueError("golpe deve ser um número de 1 a 4")
            logs.append({"lado":"jogador", "pokemon":self.player[self.player_active]["pokemon"]["nome"], **self.attack(self.player[self.player_active], self.cpu[self.cpu_active], move - 1)})
        elif kind == "trocar":
            index = action.get("pokemon")
            if not isinstance(index, int) or not 1 <= index <= 3: raise ValueError("pokemon deve ser um número de 1 a 3")
            index -= 1
            if self.player[index]["hp"] <= 0: raise ValueError("esse Pokemon está derrotado")
            if index == self.player_active: raise ValueError("esse Pokemon já está ativo")
            self.player_active = index
            logs.append({"lado":"jogador", "acao":"troca", "pokemon":self.player[index]["pokemon"]["nome"]})
        elif kind == "pocao":
            if self.potions <= 0: raise ValueError("não há poções restantes")
            active = self.player[self.player_active]
            if active["hp"] <= 0: raise ValueError("Pokemon derrotado não pode usar poção")
            old = active["hp"]; active["hp"] = min(active["pokemon"]["hp_maximo"], old + 35); self.potions -= 1
            logs.append({"lado":"jogador", "acao":"pocao", "pokemon":active["pokemon"]["nome"], "cura":active["hp"] - old})
        else: raise ValueError("tipo de ação inválido")
        if not self.alive(self.cpu):
            return logs, True, "VITORIA"
        if self.cpu[self.cpu_active]["hp"] <= 0:
            replacement = self.next_alive(self.cpu)
            self.cpu_active = replacement
            logs.append({"lado":"cpu", "acao":"troca_automatica", "pokemon":self.cpu[replacement]["pokemon"]["nome"]})
            return logs, False, "CONTINUAR"
        if self.player[self.player_active]["hp"] <= 0:
            replacement = self.next_alive(self.player)
            if replacement is not None: self.player_active = replacement
            return logs, False, "ESCOLHER_POKEMON" if replacement is not None else "DERROTA"
        logs.append({"lado":"cpu", "pokemon":self.cpu[self.cpu_active]["pokemon"]["nome"], **self.attack(self.cpu[self.cpu_active], self.player[self.player_active], random.randrange(4))})
        if self.player[self.player_active]["hp"] <= 0:
            replacement = self.next_alive(self.player)
            if replacement is not None: self.player_active = replacement
            return logs, False, "ESCOLHER_POKEMON" if replacement is not None else "DERROTA"
        if self.cpu[self.cpu_active]["hp"] <= 0:
            replacement = self.next_alive(self.cpu)
            if replacement is not None: self.cpu_active = replacement; logs.append({"lado":"cpu", "acao":"troca_automatica", "pokemon":self.cpu[replacement]["pokemon"]["nome"]})
        return logs, False, "CONTINUAR"

def run(host, port):
    catalog = load_catalog()
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server:
        server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); server.bind((host, port)); server.listen(1)
        print(f"Servidor aguardando em {host}:{port}")
        conn, addr = server.accept()
        with conn, conn.makefile("r", encoding="utf-8") as incoming:
            send(conn, {"tipo":"catalogo", "pokemon":[public_pokemon(p) for p in catalog]})
            selection = recv(incoming)
            names = selection.get("equipe", [])
            valid = {p["nome"] for p in catalog}
            if len(names) != 3 or len(set(names)) != 3 or not all(n in valid for n in names):
                send(conn, {"tipo":"erro", "mensagem":"equipe deve ter 3 Pokemon distintos do catálogo"}); return
            battle = Battle(catalog, names, selection.get("treinador", "Treinador"))
            send(conn, {"tipo":"equipe_aceita", "estado":battle.state()})
            while True:
                send(conn, {"tipo":"seu_turno", "estado":battle.state()})
                action = recv(incoming)
                try:
                    logs, ended, status = battle.process(action)
                    send(conn, {"tipo":"resumo", "logs":logs, "estado":battle.state(), "status":status})
                    if ended or status == "DERROTA":
                        record = {"vencedor": battle.trainer if status == "VITORIA" else "CPU", "equipe": [x["pokemon"]["nome"] for x in battle.player] if status == "VITORIA" else [x["pokemon"]["nome"] for x in battle.cpu], "turnos": battle.turns}
                        hall_path = ROOT / "hall_da_fama.json"
                        try:
                            hall = json.loads(hall_path.read_text(encoding="utf-8")) if hall_path.exists() else []
                        except json.JSONDecodeError:
                            hall = []
                        hall.append(record)
                        hall_path.write_text(json.dumps(hall, ensure_ascii=False, indent=2), encoding="utf-8")
                        send(conn, {"tipo":"fim", "resultado":status, "placar":battle.state(), "turnos":battle.turns}); break
                except (ValueError, KeyError, TypeError) as exc:
                    send(conn, {"tipo":"erro", "mensagem":str(exc)})

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Servidor da Arena Pokemon")
    parser.add_argument("--host", default=None); parser.add_argument("--port", type=int, default=None)
    args = parser.parse_args()
    host = args.host or input("IP do servidor [0.0.0.0]: ").strip() or "0.0.0.0"
    port = args.port or int(input("Porta [5000]: ").strip() or "5000")
    run(host, port)
