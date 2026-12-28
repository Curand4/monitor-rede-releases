# Ligar o Monitor de Rede ao seu próprio servidor

O app pode enviar um resumo do tráfego a um servidor **seu**. É opcional.

- Vem **desligado**. Nada é enviado até você informar a URL e o token.
- O app não traz endereço nem token prontos. Cada pessoa usa o próprio servidor, e os dados vão só para ele.
- Sem isso, tudo fica no seu PC.

## Ligar

1. Tenha um servidor que aceite o formato abaixo. Há um [exemplo em Python](receptor_exemplo.py).
2. Crie um token longo e aleatório, por exemplo com `python -c "import secrets; print(secrets.token_urlsafe(32))"`, e configure-o no servidor.
3. No app, em **Ajustes > Envio ao Hub**, informe:
   - **URL do Hub:** só a base, como `https://meu-servidor.exemplo`. O app acrescenta `/api/rede/pc/lote`.
   - **Token:** o mesmo do servidor.
   - **Enviar a cada:** 20 minutos, 30 minutos (padrão) ou 1 hora.
4. Marque **Enviar resumo ao Hub** e clique em **Salvar ajustes**. O campo **Situação** mostra o resultado do último envio.

Para parar, desmarque a opção e salve.

## O que é enviado

Nome e caminho dos programas, IPs de destino, domínio provável, país, empresa, volume e alertas. O conteúdo do tráfego nunca é lido nem enviado. **O caminho pode conter seu nome de usuário do Windows**, e a lista de destinos revela hábitos de uso: proteja o servidor.

- Use **HTTPS**. Com HTTP, o app avisa do risco antes de ativar, porque o token e os dados podem ser lidos no caminho.
- O token é guardado com a proteção do Windows (DPAPI), ligada ao seu usuário.
- O app não segue redirecionamentos, para não entregar o token a outro endereço.

## Requisição

```
POST {URL}/api/rede/pc/lote
Authorization: Bearer <token>
Content-Type: application/json; charset=utf-8
```

```json
{
  "lote_id": "7d0f3c1e-0000-4000-8000-000000000001",
  "dispositivo_id": "1b9a52aa-0000-4000-8000-000000000002",
  "inicio": "2026-01-10T12:00:00Z",
  "fim": "2026-01-10T12:30:00Z",
  "modo": "completo",
  "itens": [
    {
      "programa": "navegador.exe",
      "caminho": "C:\\Program Files\\Navegador\\navegador.exe",
      "assinado": true,
      "destino_ip": "203.0.113.10",
      "dominio_provavel": "exemplo.com",
      "pais": "Brasil",
      "empresa": "Empresa Exemplo",
      "bytes_enviados": 1200,
      "bytes_recebidos": 56000
    }
  ],
  "alertas": [
    {
      "tipo": "primeiro_envio",
      "programa": "navegador.exe",
      "mensagem": "Vale verificar: ...",
      "quando": "2026-01-10T12:03:00Z"
    }
  ]
}
```

| Campo | Observação |
|---|---|
| `lote_id` | Único por lote. O reenvio repete o mesmo valor: use-o para não duplicar. |
| `dispositivo_id` | Identificador aleatório e estável da instalação. |
| `inicio`, `fim` | Período somado, em UTC. Pode ser menor que o intervalo, por exemplo ao pausar ou fechar o app. |
| `modo` | `completo` ou `limitado` (sem permissão de administrador). |
| `itens` | Uma soma por programa e destino, incluindo a rede local. Pode vir vazio. |
| `bytes_enviados`, `bytes_recebidos` | `null` no modo limitado: significa "não medido", não zero. |
| `assinado` | `true`, `false` ou `null` (não verificado). |
| `dominio_provavel`, `pais`, `empresa` | `null` quando desconhecidos. |
| `alertas[].tipo` | `primeiro_envio`, `primeira_conexao`, `volume_alto`, `sem_assinatura` ou `pasta_temporaria`. |

Um período com mais de 180 KB é dividido em vários lotes, com o mesmo `inicio` e `fim`, `lote_id` diferentes e itens que não se repetem. Aceite corpos de até 256 KB.

## Respostas

| Resposta | O que o app faz |
|---|---|
| 2xx | Considera entregue. Responda 2xx também a um `lote_id` repetido. |
| Sem resposta, 5xx, 3xx, 401, 403, 404, 408, 425, 429 | Guarda o lote e tenta de novo a cada minuto, com o mesmo `lote_id`. |
| Outros 4xx | Marca o lote como recusado e não reenvia. |

Lotes não entregues são apagados depois de 7 dias.

## Ler os dados direto do PC

Sem servidor nenhum, outros programas **do mesmo PC** podem consultar a API local, somente leitura:

```
GET http://127.0.0.1:8791/api/status
Authorization: Bearer <token da API>
```

O token da API é outro e fica em **Ajustes > Copiar token da API**. Rotas: `/api/status`, `/api/agora`, `/api/programas?periodo=24h` (ou `7d`), `/api/programas/{id}` e `/api/alertas`.
