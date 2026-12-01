# Arena Pokémon 3v3

Aplicação cliente/servidor TCP para uma batalha Pokémon por turnos. O servidor é o árbitro: valida equipes e ações, calcula precisão, dano, vantagem elemental, trocas, poções, nocautes e vitória.

## Execução

Requer Python 3.10 ou superior. Em um terminal:

```bash
python server.py --host 0.0.0.0 --port 5000
```

Em outro terminal (ou outro computador na mesma rede):

```bash
python client.py --host 127.0.0.1 --port 5000 --treinador Ash
```

Também é possível executar sem argumentos e responder aos prompts de IP, porta e treinador.

## Protocolo JSON

As mensagens são objetos JSON, um por linha. O servidor envia `{ "tipo": "catalogo", "pokemon": [...] }`; o cliente responde com `{ "tipo": "equipe", "treinador": "...", "equipe": ["Bulbasaur", "Charmander", "Squirtle"] }`.

Durante a batalha, as ações são:

```json
{"tipo":"atacar","golpe":1}
{"tipo":"trocar","pokemon":2}
{"tipo":"pocao"}
```

O servidor responde com `resumo`, contendo logs, HP e equipes restantes. Ao fim, envia `fim` com `resultado` igual a `VITORIA` ou `DERROTA`.

## Regras

- Há 10 Pokémon fixos em `pokedex.json`, cada um com tipo, HP máximo e 4 golpes.
- O jogador escolhe 3 Pokémon distintos; a CPU sorteia 3 diferentes dos escolhidos.
- Trocar ou usar poção consome o turno de ataque do jogador; a CPU ainda pode atacar.
- Um golpe pode errar conforme sua precisão. O dano é calculado no servidor.
- FOGO é forte contra PLANTA; PLANTA contra AGUA; AGUA contra FOGO. A vantagem aplica 1.5x e a desvantagem 0.5x.
- A CPU é substituída automaticamente após nocaute e não ataca nesse turno. O cliente também é substituído automaticamente pelo primeiro Pokémon vivo disponível.
- Cada batalha oferece duas poções, cada uma restaurando até 35 HP.
- Cada batalha encerrada é acrescentada a `hall_da_fama.json` com vencedor, equipe e total de turnos.

## Testes

```bash
python -m unittest -v
```

## Integrantes

- Preencher com o nome completo de cada integrante do grupo.
