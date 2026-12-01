<<<<<<< HEAD
# Arena Pokémon 3v3

## Integrantes

- William Wallace
- Cristiano Emilio
- Lucas Andrade

## Descrição

A Arena Pokémon é uma aplicação cliente-servidor para batalhas Pokémon em turnos. O jogador monta uma equipe com três Pokémon e enfrenta uma equipe controlada pelo servidor. O servidor funciona como árbitro centralizado: valida as escolhas, calcula acertos e danos, controla HP, troca Pokémon, uso de poções e define o vencedor.

A comunicação entre cliente e servidor utiliza TCP, com mensagens JSON delimitadas por quebra de linha. O servidor carrega os Pokémon do arquivo `pokedex.json`.

## Estrutura do projeto

```text
Arena Pokemon/
├── server.py          # servidor e regras da batalha
├── client.py          # interface do jogador
├── pokedex.json       # catálogo com 10 Pokémon
├── test_arena.py      # testes automatizados
├── hall_da_fama.json  # histórico criado ao terminar uma batalha
└── README.md          # documentação
```

## Requisitos

- Python 3.10 ou superior
- Dois terminais para executar servidor e cliente
- Nenhuma biblioteca externa é necessária

## Execução do servidor

Abra o primeiro terminal e execute:

```bat
cd /d "C:\Users\FAMILIA\Arena Pokemon" && python server.py --host 0.0.0.0 --port 5000
```

Quando o servidor estiver pronto, será exibido:

```text
Servidor aguardando em 0.0.0.0:5000
```

Mantenha esse terminal aberto. O servidor aguarda a conexão de um cliente.

Também é possível executar `python server.py` sem argumentos. Nesse caso, o programa solicitará o IP e a porta.

## Execução do cliente

Abra um segundo terminal e execute:

```bat
cd /d "C:\Users\FAMILIA\Arena Pokemon" && python client.py --host 127.0.0.1 --port 5000 --treinador william
```

Em outro computador da mesma rede, substitua `127.0.0.1` pelo IP do computador que executa o servidor.

O cliente exibirá os 10 Pokémon disponíveis. Escolha três números distintos, por exemplo:

```text
2 3 4
```

Também são aceitos os formatos `2,3,4` e `2;3;4`.

## Interface de combate

Durante a batalha, o cliente exibe os Pokémon, HP atual, HP máximo, Pokémon ativo e quantidade de poções restantes.

As ações disponíveis são:

```text
1 a 4  Usar o golpe correspondente
5      Trocar para outro Pokémon vivo
6      Usar uma poção
```

Ao trocar ou usar uma poção, o jogador perde o ataque daquele turno. A CPU pode atacar depois dessas ações.

## Regras implementadas

- O catálogo possui 10 Pokémon fixos em `pokedex.json`.
- Cada Pokémon possui nome, tipo, HP máximo e quatro golpes.
- Cada golpe possui nome, dano base e precisão percentual.
- O jogador deve escolher três Pokémon distintos.
- A CPU sorteia três Pokémon distintos dos escolhidos pelo jogador.
- O primeiro Pokémon de cada equipe começa ativo.
- O servidor valida todas as ações recebidas.
- Um golpe pode errar de acordo com sua precisão.
- O dano é calculado no servidor.
- Quando um Pokémon da CPU é derrotado, o servidor coloca automaticamente outro Pokémon vivo em campo. A CPU não ataca nesse turno de substituição.
- Quando o Pokémon do jogador é derrotado, o próximo Pokémon vivo é colocado em campo automaticamente.
- A batalha termina quando todos os Pokémon de uma equipe forem derrotados.
- Ao finalizar, o cliente exibe `[VITORIA]` ou `[DERROTA]`.

### Vantagem elemental

A regra de tipos implementada é:

```text
FOGO > PLANTA > AGUA > FOGO
```

- Ataque com vantagem: dano multiplicado por `1.5`.
- Ataque com desvantagem: dano multiplicado por `0.5`.
- Outros tipos: dano normal.

### Poções

- O jogador começa com duas poções.
- Cada poção restaura até 35 HP do Pokémon ativo.
- A cura não ultrapassa o HP máximo.
- Pokémon derrotado não pode usar poção.

### Hall da Fama

Ao final da batalha, o servidor registra uma entrada em `hall_da_fama.json` contendo vencedor, equipe e total de turnos:

```json
{
  "vencedor": "william",
  "equipe": ["Charmander", "Squirtle", "Pikachu"],
  "turnos": 12
}
```

## Estrutura das mensagens JSON

As mensagens são enviadas como um objeto JSON por linha através da conexão TCP.

### Catálogo enviado pelo servidor

```json
{
  "tipo": "catalogo",
  "pokemon": [
    {
      "nome": "Bulbasaur",
      "tipo": "PLANTA",
      "hp_maximo": 120,
      "golpes": [
        {"nome": "Folha Navalha", "dano": 22, "precisao": 95}
      ]
    }
  ]
}
```

### Equipe escolhida pelo cliente

```json
{
  "tipo": "equipe",
  "treinador": "william",
  "equipe": ["Charmander", "Squirtle", "Pikachu"]
}
```

### Ação de ataque

O campo `golpe` varia de 1 a 4:

```json
{"tipo":"atacar","golpe":1}
```

### Ação de troca

O campo `pokemon` indica a posição de 1 a 3 na equipe:

```json
{"tipo":"trocar","pokemon":2}
```

### Ação de poção

```json
{"tipo":"pocao"}
```

### Resumo da rodada

```json
{
  "tipo": "resumo",
  "logs": [
    {
      "lado": "jogador",
      "pokemon": "Charmander",
      "golpe": "Brasa",
      "acertou": true,
      "dano": 22,
      "hp_defensor": 103
    }
  ],
  "estado": {
    "turno": 1,
    "jogador": [],
    "cpu": [],
    "pocoes_restantes": 2
  },
  "status": "CONTINUAR"
}
```

O campo `status` pode ser `CONTINUAR`, `ESCOLHER_POKEMON`, `VITORIA` ou `DERROTA`.

### Encerramento da partida

```json
{
  "tipo": "fim",
  "resultado": "VITORIA",
  "placar": {},
  "turnos": 12
}
```

Mensagens inválidas recebem uma resposta no formato:

```json
{
  "tipo": "erro",
  "mensagem": "golpe deve ser um número de 1 a 4"
}
```

## Testes

Execute os testes com:

```bat
python -m unittest -v
```

Os testes verificam o carregamento da Pokédex, troca de Pokémon e uso de poção.
=======
# arena-pokemon
Sistema de arena Pokémon desenvolvido em Python
>>>>>>> d139298c7c12ee39afe4babc8054eff3adddfd03
