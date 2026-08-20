🇺🇸 [Read in English](README.md)

# ai-log-triage

CLI que lê um log de erro (build, CI/CD, ou aplicação) e usa a API da Claude pra fazer uma triagem automática: causa provável, severidade, sugestão de correção e o quanto o modelo confia no próprio diagnóstico.

## Por que esse projeto existe

Como estagiário de Infraestrutura de TI, boa parte do trabalho é interpretar log de erro rápido pra saber por onde começar. Esse projeto automatiza a primeira leitura — não substitui investigar de verdade, mas corta o tempo de "por onde eu começo" de um log grande e ruidoso.

## Como funciona

Manda o conteúdo do log inteiro pra Claude com um system prompt que fixa o formato da resposta (causa provável / severidade / correção / confiança) e pede honestidade: se o log não tiver informação suficiente, o modelo é instruído a dizer isso explicitamente em vez de inventar um diagnóstico confiante.

## Uso

```bash
export ANTHROPIC_API_KEY="sua-chave"
pip install anthropic
python3 triage.py caminho/do/log.txt
```

## Exemplo real (log de CI com falha de conexão de banco)

Log de entrada: [`examples/build-failure.log`](./examples/build-failure.log) — falha de teste com `psycopg2.OperationalError: connection timed out`.

Saída real do modelo:

> ## Causa provavel
> O teste `test_database_connection` falhou porque a conexão TCP com o host `db.internal` (10.0.4.12:5432) atingiu timeout de 3 segundos. Isso indica que o serviço de banco de dados (Postgres) não está acessível a partir do ambiente de CI — provavelmente o container/serviço de banco não subiu, não está na mesma rede, ou há bloqueio de firewall/security group entre o runner e o host `db.internal`.
>
> ## Severidade
> **Alta** — o pipeline está bloqueando merges/deploys (abortou com exit code 1), mas o problema é de infraestrutura de teste, não de lógica de código, então não indica bug em produção.
>
> ## Sugestao de correcao
> 1. Verificar se o serviço de banco está definido e saudável no pipeline de CI (health check antes da suíte rodar).
> 2. Confirmar resolução de DNS/rede de `db.internal` a partir do runner.
> 3. Checar a variável `DATABASE_URL` usada nos testes.
> 4. Aumentar temporariamente o `connect_timeout` só pra diagnóstico.
> 5. Revisar logs do orquestrador de CI no mesmo intervalo de tempo.
>
> ## Confianca
> **Media** — o erro de conexão é claro, mas o log não mostra se o serviço de banco chegou a subir.

## Limitações

- Qualidade do diagnóstico depende inteiramente da qualidade/completude do log — log truncado ou sem stack trace gera diagnóstico de baixa confiança (por isso a seção "Confiança" existe).
- Sem integração direta com sistemas de CI (GitHub Actions, GitLab CI) ainda — hoje roda sobre um arquivo de log já exportado.
- Custo de API por chamada (não cacheia nem faz batch de múltiplos logs).
