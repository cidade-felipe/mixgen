# Roteiro simples para apresentar o código

Este roteiro foi pensado para uma apresentação sem slides, abrindo o código e explicando o projeto de forma direta.

A ideia principal é não tentar explicar todas as linhas. O melhor é mostrar a arquitetura, explicar as decisões importantes e provar que o algoritmo genético está realmente implementado.

## Resumo para decorar

Frase base:

```text
O MixGen otimiza a distribuição de orçamento entre canais de marketing.
Cada plano é um indivíduo, cada investimento por canal é um gene, e o fitness avalia lucro e risco.
O algoritmo usa crossover, mutação, reparo e seleção NSGA-II para encontrar bons trade-offs.
```

Se der branco, volte para esta ordem:

```text
Problema -> Entrada -> Indivíduo -> Fitness -> Operadores genéticos -> Pareto -> Interface -> Resultado
```

## Tempo sugerido

Para uma apresentação de 8 a 12 minutos:

- 1 minuto para o problema;
- 1 minuto para a estrutura do projeto;
- 2 minutos para a interface Streamlit;
- 5 minutos para o motor do algoritmo genético;
- 1 minuto para resultados, exportação e limitações.

Se tiver pouco tempo, corte a interface e foque no motor.

## 1. Abertura, explicando o problema

Arquivo para abrir:

```text
README.md
```

O que falar:

```text
O problema aqui é decidir como distribuir um orçamento de marketing entre vários canais.
Cada canal tem limite mínimo, limite máximo, retorno esperado, risco e saturação.
Então não é só colocar tudo no canal com maior retorno, porque existe risco, limite de capacidade e queda de eficiência quando o investimento aumenta demais.
```

Ponto importante:

```text
O objetivo é gerar um plano de investimento mais eficiente, equilibrando lucro estimado e risco.
```

## 2. Mostrar os dados de entrada

Arquivo para abrir:

```text
data/canais_marketing.csv
```

O que mostrar:

- `id`, identificador do canal;
- `canal`, nome do canal;
- `categoria`, agrupamento estratégico;
- `funil`, etapa do funil;
- `investimento_min_mil`, limite mínimo;
- `investimento_max_mil`, limite máximo;
- `receita_por_mil`, retorno esperado;
- `saturacao`, perda de eficiência conforme o canal enche;
- `risco`, incerteza do canal.

O que falar:

```text
Esses dados são as premissas do problema.
O algoritmo não inventa a realidade, ele otimiza em cima dessas premissas.
Se receita, risco ou saturação estiverem mal calibrados, o resultado também será afetado.
```

## 3. Mostrar a separação entre interface e motor

Arquivos para abrir:

```text
streamlit_app.py
src/motor_algoritmo_genetico.py
```

O que falar:

```text
Eu separei o projeto em duas partes.
O `streamlit_app.py` cuida da interface, entrada dos dados, botões, tabelas, gráficos e exportação.
O `src/motor_algoritmo_genetico.py` concentra a lógica do algoritmo genético.
Essa separação evita misturar interface com regra de negócio.
```

Por que isso é bom:

```text
Se amanhã eu quiser trocar Streamlit por uma API ou notebook, o motor continua reaproveitável.
```

## 4. Mostrar o fluxo principal da interface

Arquivo:

```text
streamlit_app.py
```

Função para procurar:

```python
def main() -> None:
```

O que falar:

```text
A função `main` é a orquestração da interface.
Ela configura a página, carrega os canais padrão, renderiza os parâmetros, mostra a tabela editável e, quando o usuário clica para calcular, chama o motor do algoritmo genético.
```

Trecho importante:

```python
resultado = executar_algoritmo_genetico(canais, config)
```

O que falar:

```text
Esse é o ponto em que a interface entrega os dados normalizados para o motor.
Daqui para frente, quem decide o melhor plano é o algoritmo genético.
```

## 5. Mostrar a normalização antes do cálculo

Função:

```python
def normalizar_canais(canais: pd.DataFrame) -> pd.DataFrame:
```

O que falar:

```text
Antes de calcular, a interface normaliza os dados.
Ela padroniza IDs, converte rótulos bonitos de volta para valores internos e garante que colunas numéricas realmente sejam números.
Isso reduz erro de entrada e evita passar sujeira para o algoritmo.
```

Impacto prático:

```text
Na prática, isso evita resultado errado por causa de acento, texto no lugar de número ou ID mal formatado.
```

## 6. Entrar no motor do algoritmo genético

Arquivo:

```text
src/motor_algoritmo_genetico.py
```

Comece mostrando:

```python
COLUNAS_OBRIGATORIAS
SINERGIAS
```

O que falar:

```text
Aqui ficam as regras mínimas do problema.
`COLUNAS_OBRIGATORIAS` define o que a base precisa ter.
`SINERGIAS` define pares de canais que geram ganho adicional quando aparecem juntos.
```

Exemplo fácil:

```text
Search Ads com SEO pode gerar sinergia, porque os dois reforçam a presença em busca.
LinkedIn com Webinar também faz sentido em B2B, porque mídia e conteúdo se complementam.
```

## 7. Explicar a configuração do algoritmo

Classe:

```python
class ConfigMarketingAG:
```

O que falar:

```text
Essa classe guarda os parâmetros do algoritmo genético.
Aqui entram orçamento, tamanho da população, número de gerações, descendentes por geração, taxa de crossover, taxa de mutação, peso do risco e semente aleatória.
```

Explicação curta:

```text
População é quantos planos candidatos eu avalio por geração.
Gerações é quantas rodadas evolutivas o algoritmo faz.
Crossover mistura dois planos.
Mutação redistribui verba para explorar alternativas.
Peso do risco controla o quanto planos arriscados são penalizados na decisão final.
```

## 8. Explicar como o indivíduo é representado

Funções para mostrar:

```python
def gerar_alocacao_inicial(...)
def reparar_alocacao(...)
```

O que falar:

```text
Cada indivíduo é uma lista de investimentos.
Cada posição da lista representa um canal.
Por exemplo, se eu tenho 10 canais, o indivíduo é uma lista com 10 números.
```

Exemplo:

```text
[12, 10, 5, 8] significa investir 12 mil no primeiro canal, 10 no segundo, 5 no terceiro e 8 no quarto.
```

Sobre `gerar_alocacao_inicial`:

```text
A população inicial já nasce válida.
Ela começa colocando o mínimo em cada canal e distribui o orçamento restante sem passar dos máximos.
```

Sobre `reparar_alocacao`:

```text
Depois de crossover e mutação, um plano pode ficar inválido.
Então essa função repara o indivíduo, garantindo que os investimentos respeitem mínimo, máximo e orçamento total.
```

Ponto forte:

```text
Esse reparo é importante porque mantém o algoritmo buscando soluções reais, não planos impossíveis.
```

## 9. Explicar receita, saturação e sinergia

Funções:

```python
def calcular_receitas_por_canal(...)
def calcular_sinergia(...)
def calcular_metricas_plano(...)
```

O que falar sobre receita:

```text
A receita não cresce de forma perfeitamente linear.
O código usa saturação para reduzir o retorno marginal quando o investimento se aproxima do limite máximo do canal.
Isso representa uma situação real de marketing: depois de certo ponto, colocar mais dinheiro no mesmo canal rende menos.
```

O que falar sobre sinergia:

```text
A sinergia adiciona receita quando dois canais complementares recebem investimento.
Ela usa a menor receita do par como base, para evitar exagerar o bônus quando só um canal é muito forte.
```

O que falar sobre métricas:

```text
`calcular_metricas_plano` junta tudo: receita por canal, sinergia, investimento total, lucro e risco ponderado.
Essa função é a base para avaliar se um plano é bom ou ruim.
```

## 10. Explicar exatamente onde está o fitness

Função mais importante para mostrar:

```python
def avaliar_individuo(individuo: Sequence[int], canais: pd.DataFrame) -> tuple[float, float]:
```

O que falar:

```text
Aqui está a função de fitness.
Ela chama `calcular_metricas_plano` e retorna dois objetivos: lucro estimado e risco ponderado.
```

Trecho para apontar:

```python
return metricas.lucro_estimado_mil, metricas.risco_ponderado_mil
```

Depois mostre:

```python
creator.create('FitnessMarketing', base.Fitness, weights=(1.0, -1.0))
```

O que falar:

```text
O peso `1.0` significa maximizar lucro.
O peso `-1.0` significa minimizar risco.
Então o fitness é multiobjetivo: o algoritmo tenta encontrar planos lucrativos, mas sem ignorar o risco.
```

Frase para decorar:

```text
O fitness não é uma nota única. Ele avalia dois objetivos ao mesmo tempo: ganhar mais e arriscar menos.
```

## 11. Explicar crossover e mutação

Funções:

```python
def cruzamento_com_reparo(...)
def mutacao_redistribuir(...)
```

O que falar sobre crossover:

```text
O crossover combina dois planos candidatos.
Ele troca trechos da lista de investimentos entre dois indivíduos e depois repara os filhos para manter as restrições.
```

O que falar sobre mutação:

```text
A mutação simula uma decisão de marketing bem real: tirar um pouco de verba de um canal e colocar em outro.
Isso ajuda o algoritmo a explorar soluções que talvez não aparecessem só combinando planos existentes.
```

Frase de apoio:

```text
Crossover aproveita o que já parece bom. Mutação cria variação para escapar de soluções repetidas.
```

## 12. Explicar a toolbox da DEAP

Função:

```python
def criar_toolbox(...)
```

O que falar:

```text
A toolbox é onde eu registro para a biblioteca DEAP como o algoritmo funciona.
Aqui eu digo como criar indivíduos, como criar população, como avaliar fitness, como cruzar, como mutar e como selecionar.
```

Ponto importante:

```python
toolbox.register('select', tools.selNSGA2)
```

O que falar:

```text
A seleção usa NSGA-II, que é adequada para problema multiobjetivo.
Ela ajuda a manter planos que representam bons trade-offs entre lucro e risco.
```

## 13. Explicar a execução completa

Função principal do motor:

```python
def executar_algoritmo_genetico(...)
```

O que falar:

```text
Essa função executa o ciclo completo.
Ela cria a população inicial, avalia os indivíduos, gera descendentes por crossover e mutação, seleciona os melhores trade-offs com NSGA-II e atualiza a fronteira de Pareto a cada geração.
```

Fluxo simples para falar:

```text
População inicial -> Avaliação -> Descendentes -> Avaliação -> Seleção -> Pareto -> Repetição por várias gerações
```

Ponto de código:

```python
descendentes = algorithms.varOr(...)
```

O que falar:

```text
Esse trecho gera os novos indivíduos usando as probabilidades de crossover e mutação definidas na configuração.
```

## 14. Explicar a fronteira de Pareto e o plano recomendado

Funções:

```python
def escolher_plano_recomendado(...)
def montar_fronteira_pareto(...)
```

O que falar sobre Pareto:

```text
Como existem dois objetivos, lucro e risco, não existe sempre um único melhor plano absoluto.
A fronteira de Pareto guarda planos que são eficientes em algum trade-off.
```

Explicação simples:

```text
Um plano está na fronteira quando não existe outro plano claramente melhor em tudo ao mesmo tempo.
```

O que falar sobre escolha final:

```text
Depois de montar a fronteira, eu escolho uma recomendação única usando um score.
Esse score é lucro menos uma penalização pelo risco.
```

Trecho:

```python
individuo.fitness.values[0] - config.peso_risco_decisao * individuo.fitness.values[1]
```

Frase para decorar:

```text
O Pareto mostra as boas alternativas. O score escolhe uma delas para virar recomendação prática.
```

## 15. Voltar para a interface e mostrar resultado

Arquivo:

```text
streamlit_app.py
```

Função:

```python
def renderizar_resultado(resultado) -> None:
```

O que falar:

```text
Depois que o motor retorna o resultado, a interface mostra métricas, plano recomendado, downloads e gráficos.
```

Mostrar:

- receita estimada;
- lucro estimado;
- risco ponderado;
- sinergia;
- tabela do plano recomendado;
- gráficos por canal, categoria, funil, Pareto e convergência.

Ponto sobre exportação:

```text
Os botões de exportação usam o resultado salvo em sessão, então o usuário consegue baixar CSV ou XLSX sem perder o cálculo.
```

## 16. Fechamento

O que falar:

```text
Resumindo, o projeto pega uma base de canais com restrições e premissas de retorno, transforma cada distribuição de orçamento em um indivíduo, avalia cada plano por lucro e risco, evolui a população com crossover e mutação, e usa Pareto para encontrar bons trade-offs.
```

Última frase:

```text
A principal vantagem é transformar uma decisão manual e difícil de comparar em uma busca automatizada por planos mais eficientes, considerando retorno, risco, saturação e sinergia entre canais.
```

## Perguntas que podem aparecer

### Onde está o fitness?

Resposta curta:

```text
Está em `avaliar_individuo`, no arquivo `src/motor_algoritmo_genetico.py`.
Ele retorna lucro estimado e risco ponderado.
```

### Por que não maximiza só receita?

Resposta curta:

```text
Porque receita sozinha ignora custo e risco.
O projeto usa lucro e risco para recomendar um plano mais equilibrado.
```

### Por que algoritmo genético?

Resposta curta:

```text
Porque o espaço de combinações cresce muito quando existem vários canais, limites e trade-offs.
O algoritmo genético consegue explorar muitas combinações sem testar tudo de forma exaustiva.
```

### O resultado é sempre ótimo?

Resposta curta:

```text
Não necessariamente ótimo global.
É uma heurística evolutiva que busca boas soluções dentro das premissas, gera uma fronteira de Pareto e escolhe uma recomendação prática.
```

### O que garante que os planos são válidos?

Resposta curta:

```text
As funções de validação e reparo.
`validar_orcamento` garante orçamento possível, e `reparar_alocacao` corrige indivíduos para respeitar mínimo, máximo e soma total.
```

### O que são sinergias?

Resposta curta:

```text
São bônus de receita quando dois canais complementares recebem investimento.
Isso representa o efeito combinado de canais que funcionam melhor juntos.
```

### Qual é a limitação principal?

Resposta curta:

```text
O algoritmo depende das premissas de entrada.
Se receita esperada, risco, saturação ou sinergia estiverem mal calibrados, o resultado também fica limitado.
```

## Versão de 2 minutos

```text
O MixGen resolve um problema de alocação de orçamento em marketing.
Cada canal tem mínimo, máximo, retorno esperado, saturação e risco.
No algoritmo genético, cada plano é um indivíduo e cada investimento por canal é um gene.

A população inicial já nasce válida, respeitando orçamento e limites.
O fitness está em `avaliar_individuo` e retorna dois objetivos: lucro estimado e risco ponderado.
O lucro é maximizado e o risco é minimizado, usando `weights=(1.0, -1.0)` no DEAP.

Durante as gerações, o algoritmo cruza planos, aplica mutações redistribuindo verba e repara indivíduos inválidos.
A seleção usa NSGA-II, então o sistema mantém bons trade-offs entre lucro e risco na fronteira de Pareto.
No final, ele escolhe uma recomendação usando lucro menos penalização de risco.

A interface Streamlit serve para editar premissas, rodar o algoritmo, visualizar métricas, gráficos e exportar o plano.
```
