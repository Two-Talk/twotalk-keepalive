# twotalk-keepalive

Mantém acordados os serviços do Two Talk que rodam em plano gratuito. Um workflow do GitHub Actions acessa cada
endereço de saúde a cada 10 minutos.

Este repositório é **público** e não guarda código, endereço nem dado dos serviços. A única entrada é o segredo
`PING_URLS`. **Nunca escreva um endereço ou uma senha nos arquivos.**

## Incluir ou remover um serviço

1. Abra **Settings → Secrets and variables → Actions**.
2. Edite o segredo `PING_URLS`, com **um endereço por linha**:

   ```
   https://servico-um.example.com/health
   https://servico-dois.example.com/health
   ```

   O GitHub não mostra o valor atual: ao editar, escreva a **lista completa** de novo. Linhas vazias e iniciadas por
   `#` são ignoradas.

3. Em **Actions → keepalive → Run workflow**, rode uma vez para conferir.

Use somente endereços de saúde, que não exigem senha nem token e não mudam dados.

## Ler o resultado

O log mostra `serviço 1: ok`. O número é a posição do endereço no segredo, sem contar linhas vazias e comentários.
Quando um serviço não responde, a execução falha e o log informa o número, sem o endereço.

## Limites

- O agendamento do GitHub pode atrasar de 10 a 30 minutos, e o Render gratuito dorme depois de cerca de 15 minutos sem
  acesso. Use também um monitor externo, como o [UptimeRobot](https://uptimerobot.com), a cada 5 minutos.
- O GitHub desativa workflows agendados em repositórios sem atividade por 60 dias. Se acontecer, reative em
  **Actions**.
