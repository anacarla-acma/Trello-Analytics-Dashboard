# Dashboard de produtividade e automação de dados do Trello

**Google Sheets · Google Apps Script · Data analytics**

Desenvolvimento com apoio de inteligência artificial — Ana Carla Machado Alves.

[Português](#português) | [English](#english)

![Mockup do painel com dados inteiramente fictícios](assets/dashboard-demo.svg)

*Ilustração conceitual criada para o portfólio. Os números não representam dados reais nem resultados medidos.*

## Português

### Contexto e objetivo

O projeto surgiu da necessidade de organizar exportações do Trello e transformar registros de demandas em informações úteis para acompanhamento de projetos de engenharia. A automação reduz etapas manuais de preparação de planilhas e oferece uma visão consolidada de atividades, responsáveis, status e prazos.

### Funcionalidades da versão publicada (V9.5)

- Filtragem de cartões da lista de demandas e remoção de registros de modelo.
- Tratamento dos campos de responsáveis, datas e identificação de projetos.
- Classificação de status: em aberto, em andamento e concluído.
- Cálculo de tempos entre pedido, início, primeira entrega e conclusão.
- Dashboard com filtros por responsável, projetista, status e ano (2025/2026).
- Indicadores de duração e carga de trabalho, com gráficos de status e evolução mensal de entregas.

### Fluxo de processamento

**Exportação do Trello → Google Sheets → tratamento e classificação → indicadores → dashboard e análise de resultados.**

### Tecnologias e participação

Google Apps Script (JavaScript), Google Sheets, fórmulas de planilha e gráficos. Desenvolvimento com apoio de IA, incluindo definição de requisitos, revisão das regras de negócio, testes e ajustes.

### Como funciona

O arquivo [trello.gs](trello.gs) contém código **JavaScript para Google Apps Script**. A extensão foi corrigida para refletir a linguagem utilizada. Não deve ser executado como Python.

A versão utiliza uma planilha com cabeçalhos específicos da exportação original (incluindo List, Members e Custom fields). O script modifica a primeira aba, excluindo linhas e colunas, e recria o conteúdo das abas de análise. Não execute em uma planilha original de produção: utilize uma cópia de teste com dados fictícios. A adaptação a outros formatos CSV, equipes ou anos exige revisão da configuração e dos cálculos.

**Estado:** protótipo contextualizado. O código histórico contém referências nominais de equipe e regras específicas do contexto original; não constitui uma versão genérica pronta para redistribuição. A demonstração acima não contém dados reais.

## English

### Overview

A Google Sheets automation project designed to convert Trello exports into structured engineering project records and management indicators.

### Features

- Filter and clean exported demand records.
- Extract responsibilities, dates and project identifiers.
- Classify project status and calculate durations between workflow milestones.
- Filter dashboard results by team member, project designer, status and year.
- Display project status and monthly delivery charts.

**Workflow:** Trello export → Google Sheets → data preparation → indicators → dashboard.

### Technology and contribution

Google Apps Script (JavaScript), Google Sheets, spreadsheet formulas and charts. AI-assisted development, with requirements definition, business-rule review, testing and refinement.

The source file [trello.gs](trello.gs) uses Apps Script (JavaScript), not Python. It modifies its input spreadsheet and depends on a particular export schema and team configuration. Use synthetic data in a separate test spreadsheet. The illustration above is a portfolio mockup, not an actual operational screenshot or measured result.

---

Ana Carla Machado Alves · Portfólio de automação e análise de dados
