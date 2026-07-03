/**
 * Automação Avançada V9.5 (Dashboard Interativo com Gráfico Dinâmico)
 * Tratamento de Dados do Trello, Métricas de SLA e Gráfico Acoplado à QUERY.
 */
function OrganizarTrelloOficialFinal() {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var abaPrincipal = ss.getSheets()[0];
  
  var ultimaLinha = abaPrincipal.getLastRow();
  if (ultimaLinha < 2) return;
  
  // =========================================================================
  // PASSO 1: SANEAMENTO DA BASE E FILTRAGEM ESTRITA DE LISTAS (2025 E 2026)
  // =========================================================================
  var cabecalhos = abaPrincipal.getRange(1, 1, 1, abaPrincipal.getLastColumn()).getValues()[0];
  
  var colListOriginalIdx = cabecalhos.indexOf("List") + 1;
  var colCardOriginalIdx = cabecalhos.indexOf("Card") + 1;
  
  if (colListOriginalIdx === 0) {
    SpreadsheetApp.getUi().alert("Erro Crítico: Coluna 'List' não encontrada para filtragem.");
    return;
  }

  var dadosLinhas = abaPrincipal.getRange(2, 1, ultimaLinha - 1, abaPrincipal.getLastColumn()).getValues();
  
  for (var i = dadosLinhas.length - 1; i >= 0; i--) {
    var nomeLista = String(dadosLinhas[i][colListOriginalIdx - 1]).trim().toLowerCase();
    var nomeCard = colCardOriginalIdx > 0 ? String(dadosLinhas[i][colCardOriginalIdx - 1]).trim().toLowerCase() : "";
    
    var ehBancoDemandas = (nomeLista.indexOf("banco de demandas") !== -1);
    var ehModelo = (nomeCard.indexOf("modelos de cartões") !== -1 || nomeCard.indexOf("modelo de cartão") !== -1);
    
    if (!ehBancoDemandas || ehModelo) {
      abaPrincipal.deleteRow(i + 2);
    }
  }

  ultimaLinha = abaPrincipal.getLastRow();
  if (ultimaLinha < 2) return;
  
  cabecalhos = abaPrincipal.getRange(1, 1, 1, abaPrincipal.getLastColumn()).getValues()[0];
  var colunasParaExcluir = ["Board", "Start", "Due", "Due complete", "Checklists (items progress)", "URL"];
  
  for (var c = cabecalhos.length - 1; c >= 0; c--) {
    if (colunasParaExcluir.indexOf(cabecalhos[c]) !== -1) {
      abaPrincipal.deleteColumn(c + 1);
    }
  }
  
  cabecalhos = abaPrincipal.getRange(1, 1, 1, abaPrincipal.getLastColumn()).getValues()[0];
  var colMembersIdx = cabecalhos.indexOf("Members") + 1;
  var colCustomFieldsIdx = cabecalhos.indexOf("Custom fields") + 1;
  
  var colCardIdx = cabecalhos.indexOf("Card");
  var colListIdx = cabecalhos.indexOf("List");
  var colDescIdx = cabecalhos.indexOf("Description");
  var colLabelsIdx = cabecalhos.indexOf("Labels");
  
  // =========================================================================
  // PASSO 2: EXTRAÇÃO, HIGIENIZAÇÃO E PROCESSAMENTO DAS REGRAS DE NEGÓCIO
  // =========================================================================
  var dadosMembers = abaPrincipal.getRange(2, colMembersIdx, ultimaLinha - 1, 1).getValues();
  var dadosCustom = abaPrincipal.getRange(2, colCustomFieldsIdx, ultimaLinha - 1, 1).getValues();
  
  var listaDesenhistas = [];
  var listaProjetistas = [];
  var cPedido = [], cInicio = [], cEntrega = [], cConclusao = [], cCodigo = [], cTempoDias = [], cStatusReal = [];
  var cTempoAteInicio = [], cTempoAteEntrega = [], cTempoAteConclusao = [];
  
  var emExecucaoDesenhista = {"Carlos": 0, "Bruno": 0, "Ana Carla": 0, "Ana Beatriz": 0};
  
  var acumuladorSLA = {
    "Carlos": { somaDias: 0, totalProjetos: 0 },
    "Bruno": { somaDias: 0, totalProjetos: 0 },
    "Ana Carla": { somaDias: 0, totalProjetos: 0 },
    "Ana Beatriz": { somaDias: 0, totalProjetos: 0 }
  };

  var mesesNome = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"];
  var prodMensal = {
    "Carlos": [0,0,0,0,0,0,0,0,0,0,0,0],
    "Bruno": [0,0,0,0,0,0,0,0,0,0,0,0],
    "Ana Carla": [0,0,0,0,0,0,0,0,0,0,0,0],
    "Ana Beatriz": [0,0,0,0,0,0,0,0,0,0,0,0]
  };

  var projetistasUnicos = {};

  for (var i = 0; i < ultimaLinha - 1; i++) {
    var celulaMembro = String(dadosMembers[i][0]).trim();
    var desenhistaDaLinha = "";
    var projetistaDaLinha = "";
    
    if (celulaMembro && celulaMembro !== "" && celulaMembro !== "undefined" && celulaMembro !== "null") {
      var nomesDaCelula = celulaMembro.split("|").map(function(n) { return n.trim(); });
      for (var m = 0; m < nomesDaCelula.length; m++) {
        var nomeCompleto = nomesDaCelula[m];
        var nomeTratado = tratarNomeEquipeAux(nomeCompleto);
        if (["Carlos", "Bruno", "Ana Carla", "Ana Beatriz"].indexOf(nomeTratado) !== -1) {
          desenhistaDaLinha = nomeTratado;
        } else {
          projetistaDaLinha = nomeTratado;
          if (projetistaDaLinha !== "") {
            projetistasUnicos[projetistaDaLinha] = true;
          }
        }
      }
    }
    listaDesenhistas.push([desenhistaDaLinha]);
    listaProjetistas.push([projetistaDaLinha]);
    
    var textoCustom = String(dadosCustom[i][0]);
    var dataPedRaw = extrairSubCampoAux(textoCustom, "Data do pedido de desenho", true);
    var dataInicioRaw = extrairSubCampoAux(textoCustom, "data de início do desenho", true);
    var data1EntregaRaw = extrairSubCampoAux(textoCustom, "Data da 1ª entrega", true);
    var dataConcRaw = extrairSubCampoAux(textoCustom, "Data de conclusão do desenho", true);
    var codigoLimpo = extrairSubCampoAux(textoCustom, "Código do projeto de revisão", false);

    var statusProjeto = "Em Aberto";
    if (dataConcRaw) {
      statusProjeto = "Concluído";
    } else if (dataInicioRaw && !dataConcRaw) {
      statusProjeto = "Em Andamento";
    } else if (dataPedRaw && !dataInicioRaw) {
      statusProjeto = "Em Aberto";
    }
    cStatusReal.push([statusProjeto]);

    if (desenhistaDaLinha && emExecucaoDesenhista[desenhistaDaLinha] !== undefined) {
      if (statusProjeto === "Em Andamento") emExecucaoDesenhista[desenhistaDaLinha]++;
    }

    var tAteInicio = "";
    if (dataPedRaw && dataInicioRaw) {
      var dPed = new Date(dataPedRaw);
      var dIni = new Date(dataInicioRaw);
      var diff = dIni.getTime() - dPed.getTime();
      tAteInicio = Math.ceil(diff / (1000 * 3600 * 24));
      if (tAteInicio < 0) tAteInicio = 0;
    }
    cTempoAteInicio.push([tAteInicio]);

    var tAteEntrega = "";
    if (dataInicioRaw && data1EntregaRaw) {
      var dIni = new Date(dataInicioRaw);
      var dEnt = new Date(data1EntregaRaw);
      var diff = dEnt.getTime() - dIni.getTime();
      tAteEntrega = Math.ceil(diff / (1000 * 3600 * 24));
      if (tAteEntrega < 0) tAteEntrega = 0;
    }
    cTempoAteEntrega.push([tAteEntrega]);

    var tAteConclusao = "";
    if (data1EntregaRaw && dataConcRaw) {
      var dEnt = new Date(data1EntregaRaw);
      var dConc = new Date(dataConcRaw);
      var diff = dConc.getTime() - dEnt.getTime();
      tAteConclusao = Math.ceil(diff / (1000 * 3600 * 24));
      if (tAteConclusao < 0) tAteConclusao = 0;
    }
    cTempoAteConclusao.push([tAteConclusao]);

    var diferencaDias = "";
    if (dataInicioRaw && dataConcRaw) {
      var d1 = new Date(dataInicioRaw);
      var d2 = new Date(dataConcRaw);
      var tempo = d2.getTime() - d1.getTime();
      diferencaDias = Math.ceil(tempo / (1000 * 3600 * 24));
      if (diferencaDias < 0) diferencaDias = 0;
      
      if (desenhistaDaLinha && acumuladorSLA[desenhistaDaLinha] !== undefined) {
        acumuladorSLA[desenhistaDaLinha].somaDias += diferencaDias;
        acumuladorSLA[desenhistaDaLinha].totalProjetos++;
      }
      
      var referenData = dataConcRaw ? dataConcRaw : dataInicioRaw;
      var mesIdx = parseInt(referenData.split("-")[1], 10) - 1;
      if (desenhistaDaLinha && prodMensal[desenhistaDaLinha] && mesIdx >= 0 && mesIdx <= 11) {
        prodMensal[desenhistaDaLinha][mesIdx]++;
      }
    }
    
    cTempoDias.push([diferencaDias]);
    cPedido.push([formatarPraBRAux(dataPedRaw)]);
    cInicio.push([formatarPraBRAux(dataInicioRaw)]); 
    cEntrega.push([formatarPraBRAux(data1EntregaRaw)]);
    cConclusao.push([formatarPraBRAux(dataConcRaw)]);
    cCodigo.push([codigoLimpo]);
  }
  
  // =========================================================================
  // PASSO 3: INJEÇÃO DE COLUNAS TRATADAS E ESTILIZAÇÃO
  // =========================================================================
  var proximaCol = abaPrincipal.getLastColumn() + 1;
  var novasColunas = [
    {nome: "Desenhista", dados: listaDesenhistas},
    {nome: "Projetista", dados: listaProjetistas},
    {nome: "Data do Pedido", dados: cPedido},
    {nome: "Início do Desenho", dados: cInicio},
    {nome: "Data da 1ª Entrega", dados: cEntrega},
    {nome: "Conclusão do Desenho", dados: cConclusao},
    {nome: "Tempo até Início", dados: cTempoAteInicio},
    {nome: "Tempo até 1ª Entrega", dados: cTempoAteEntrega},
    {nome: "Tempo até Conclusão", dados: cTempoAteConclusao},
    {nome: "Tempo de Demanda", dados: cTempoDias}, 
    {nome: "Código do Projeto", dados: cCodigo},
    {nome: "Status Real", dados: cStatusReal}
  ];
  
  for (var k = 0; k < novasColunas.length; k++) {
    var colObj = novasColunas[k];
    abaPrincipal.getRange(1, proximaCol).setValue(colObj.nome);
    abaPrincipal.getRange(2, proximaCol, colObj.dados.length, 1).setValues(colObj.dados);
    proximaCol++;
  }
  
  cabecalhos = abaPrincipal.getRange(1, 1, 1, abaPrincipal.getLastColumn()).getValues()[0];
  var colunasLimpezaFinal = ["Members", "Custom fields"];
  for (var c = cabecalhos.length - 1; c >= 0; c--) {
    if (colunasLimpezaFinal.indexOf(cabecalhos[c]) !== -1) abaPrincipal.deleteColumn(c + 1);
  }

  if (colCardIdx !== -1) abaPrincipal.getRange(1, colCardIdx + 1).setValue("Cartão");
  if (colListIdx !== -1) abaPrincipal.getRange(1, colListIdx + 1).setValue("Lista");
  if (colDescIdx !== -1) abaPrincipal.getRange(1, colDescIdx + 1).setValue("Descrição");
  if (colLabelsIdx !== -1) abaPrincipal.getRange(1, colLabelsIdx + 1).setValue("Informações");
  
  var totalColunas = abaPrincipal.getLastColumn();
  abaPrincipal.getRange(1, 1, ultimaLinha, totalColunas).setFontFamily("Segoe UI").setFontSize(10);
  abaPrincipal.getRange(1, 1, 1, totalColunas).setBackground("#1F4E78").setFontColor("#FFFFFF").setFontWeight("bold").setHorizontalAlignment("center");
  for (var r = 2; r <= ultimaLinha; r++) {
    if (r % 2 === 0) abaPrincipal.getRange(r, 1, 1, totalColunas).setBackground("#F2F5F9");
  }
  abaPrincipal.getRange(1, 1, ultimaLinha, totalColunas).setBorder(true, true, true, true, true, true, "#D9D9D9", SpreadsheetApp.BorderStyle.SOLID);
  for (var col = 1; col <= totalColunas; col++) {
    abaPrincipal.autoResizeColumn(col);
    abaPrincipal.setColumnWidth(col, Math.min(abaPrincipal.getColumnWidth(col) + 35, 350));
  }

  // Mapeamento de letras de colunas geradas para as fórmulas do dashboard
  cabecalhosNovos = abaPrincipal.getRange(1, 1, 1, abaPrincipal.getLastColumn()).getValues()[0];
  var letLista = String.fromCharCode(65 + cabecalhosNovos.indexOf("Lista"));
  var letDesenhista = String.fromCharCode(65 + cabecalhosNovos.indexOf("Desenhista"));
  var letProjetista = String.fromCharCode(65 + cabecalhosNovos.indexOf("Projetista"));
  var letAteInicio = String.fromCharCode(65 + cabecalhosNovos.indexOf("Tempo até Início"));
  var letAte1Entrega = String.fromCharCode(65 + cabecalhosNovos.indexOf("Tempo até 1ª Entrega"));
  var letAteConclusao = String.fromCharCode(65 + cabecalhosNovos.indexOf("Tempo até Conclusão"));

  // =========================================================================
  // PASSO 4: DASHBOARD COM FILTROS AVANÇADOS E GRÁFICO DINÂMICO ACOPLADO
  // =========================================================================
  var nomeAbaPrincipal = abaPrincipal.getName();
  var abaDash = ss.getSheetByName("Dashboard");
  if (!abaDash) abaDash = ss.insertSheet("Dashboard");
  else {
    var graficosAntigos = abaDash.getCharts();
    for (var g = 0; g < graficosAntigos.length; g++) abaDash.removeChart(graficosAntigos[g]);
    abaDash.clear();
  }
  abaDash.activate();
  
  abaDash.getRange("A1:N1").merge().setValue("📊 PAINEL DE CONTROLE GERENCIAL (TRELLO 2025/2026)")
         .setFontSize(14).setFontWeight("bold").setFontColor("#1F4E78").setVerticalAlignment("middle");
  
  abaDash.getRange("A3").setValue("Filtrar Desenhista:").setFontWeight("bold").setHorizontalAlignment("right");
  abaDash.getRange("B3").setValue("TODOS");
  abaDash.getRange("B3").setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(["TODOS", "Carlos", "Bruno", "Ana Carla", "Ana Beatriz"]).setAllowInvalid(false).build());
  
  abaDash.getRange("A4").setValue("Filtrar Status:").setFontWeight("bold").setHorizontalAlignment("right");
  abaDash.getRange("B4").setValue("TODOS");
  abaDash.getRange("B4").setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(["TODOS", "Em Aberto", "Em Andamento", "Concluído"]).setAllowInvalid(false).build());

  abaDash.getRange("A5").setValue("Filtrar Ano:").setFontWeight("bold").setHorizontalAlignment("right");
  abaDash.getRange("B5").setValue("TODOS");
  abaDash.getRange("B5").setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(["TODOS", "2025", "2026"]).setAllowInvalid(false).build());

  abaDash.getRange("A6").setValue("Filtrar Projetista:").setFontWeight("bold").setHorizontalAlignment("right");
  abaDash.getRange("B6").setValue("TODOS");
  var listaProjetistasValidacao = ["TODOS"].concat(Object.keys(projetistasUnicos).sort());
  abaDash.getRange("B6").setDataValidation(SpreadsheetApp.newDataValidation().requireValueInList(listaProjetistasValidacao).setAllowInvalid(false).build());

  // Card: Totalizador Escrito Dinâmico
  abaDash.getRange("D3:F3").merge().setValue("📋 RESUMO DA SELEÇÃO ATUAL").setFontSize(9).setFontColor("#595959").setHorizontalAlignment("center").setFontWeight("bold");
  
  var formulaTextoDinamico = '=IF(OR(A14=""; ISERR(A14)); "Nenhum projeto encontrado para este filtro"; ' +
                             '"Tem " & COUNTA(A14:A) & " projeto(s) " & LOWER(IF(B4="TODOS";"em geral";B4)) & ' +
                             '" com desenhista " & IF(B3="TODOS";"Geral";B3) & ' +
                             '" e projetista " & IF(B6="TODOS";"Geral";B6) & ' +
                             '" no ano de " & IF(B5="TODOS";"2025/2026";B5))';
                             
  abaDash.getRange("D4:F6").merge().setFormula(formulaTextoDinamico)
         .setFontSize(10).setFontColor("#1F4E78").setFontWeight("bold").setHorizontalAlignment("center").setVerticalAlignment("middle").setWrap(true);
  abaDash.getRange("D3:F6").setBorder(true, true, true, true, true, true, "#D9D9D9", SpreadsheetApp.BorderStyle.SOLID).setBackground("#F8F9FA");

  // Médias de Desempenho (SLA)
  abaDash.getRange("H3:K3").merge().setValue("⏱️ MÉDIAS DE DESEMPENHO (DIAS)").setFontSize(9).setFontColor("#FFFFFF").setHorizontalAlignment("center").setFontWeight("bold").setBackground("#2F5597");
  
  abaDash.getRange("H4").setValue("Média Até Início (Desenhista + Ano):").setFontSize(9).setFontWeight("bold");
  var fMedInicio = '=IFERROR(AVERAGEIFS(\'' + nomeAbaPrincipal + '\'!' + letAteInicio + ':$' + letAteInicio + '; ' +
                     '\'' + nomeAbaPrincipal + '\'!' + letDesenhista + ':$' + letDesenhista + '; IF(B3="TODOS";"<>";B3); ' +
                     '\'' + nomeAbaPrincipal + '\'!' + letLista + ':$' + letLista + '; IF(B5="TODOS";"*";B5&"*")); 0)';
  abaDash.getRange("K4").setFormula(fMedInicio).setFontWeight("bold").setNumberFormat("0.0 \"dias\"");

  abaDash.getRange("H5").setValue("Média Até 1ª Entrega (Desenhista + Ano):").setFontSize(9).setFontWeight("bold");
  var fMedEntrega = '=IFERROR(AVERAGEIFS(\'' + nomeAbaPrincipal + '\'!' + letAte1Entrega + ':$' + letAte1Entrega + '; ' +
                      '\'' + nomeAbaPrincipal + '\'!' + letDesenhista + ':$' + letDesenhista + '; IF(B3="TODOS";"<>";B3); ' +
                      '\'' + nomeAbaPrincipal + '\'!' + letLista + ':$' + letLista + '; IF(B5="TODOS";"*";B5&"*")); 0)';
  abaDash.getRange("K5").setFormula(fMedEntrega).setFontWeight("bold").setNumberFormat("0.0 \"dias\"");

  abaDash.getRange("H6").setValue("Média Até Conclusão (Cruzada Completa):").setFontSize(9).setFontWeight("bold").setFontColor("#C00000");
  var fMedConclusao = '=IFERROR(AVERAGEIFS(\'' + nomeAbaPrincipal + '\'!' + letAteConclusao + ':$' + letAteConclusao + '; ' +
                        '\'' + nomeAbaPrincipal + '\'!' + letDesenhista + ':$' + letDesenhista + '; IF(B3="TODOS";"<>";B3); ' +
                        '\'' + nomeAbaPrincipal + '\'!' + letProjetista + ':$' + letProjetista + '; IF(B6="TODOS";"<>";B6); ' +
                        '\'' + nomeAbaPrincipal + '\'!' + letLista + ':$' + letLista + '; IF(B5="TODOS";"*";B5&"*")); 0)';
  abaDash.getRange("K6").setFormula(fMedConclusao).setFontWeight("bold").setFontColor("#C00000").setNumberFormat("0.0 \"dias\"");
  
  abaDash.getRange("H3:K6").setBorder(true, true, true, true, true, true, "#BFBFBF", SpreadsheetApp.BorderStyle.SOLID);
  abaDash.getRange("K4:K6").setHorizontalAlignment("right");

  // Tabela de distribuição lateral
  abaDash.getRange("M3:N3").merge().setValue("⚠️ Em Andamento").setFontSize(9).setFontWeight("bold").setBackground("#7F7F7F").setFontColor("#FFFFFF").setHorizontalAlignment("center");
  abaDash.getRange(4, 13).setValue("Desenhista").setBackground("#D9D9D9").setFontWeight("bold").setFontSize(9);
  abaDash.getRange(4, 14).setValue("Qtd").setBackground("#D9D9D9").setFontWeight("bold").setFontSize(9).setHorizontalAlignment("center");
  
  var dLinha = 5;
  for (var des in emExecucaoDesenhista) {
    abaDash.getRange(dLinha, 13).setValue(des).setFontSize(9);
    abaDash.getRange(dLinha, 14).setValue(emExecucaoDesenhista[des]).setFontSize(9).setHorizontalAlignment("center");
    dLinha++;
  }
  abaDash.getRange("M3:N8").setBorder(true, true, true, true, true, true, "#BFBFBF", SpreadsheetApp.BorderStyle.SOLID);

  // =========================================================================
  // CRIAÇÃO DA TABELA AUXILIAR INVISÍVEL PARA O GRÁFICO DINÂMICO (COLUNAS P e Q)
  // =========================================================================
  abaDash.getRange("P3").setFormula('=QUERY(A13:F; "SELECT A, COUNT(B) WHERE A IS NOT NULL GROUP BY A PIVOT F"; 1)');

  // Montagem do Gráfico de Barras Empilhadas acoplado ao Filtro
  var graficoDinamico = abaDash.newChart()
    .setChartType(Charts.ChartType.BAR)
    .addRange(abaDash.getRange("P3:S10")) // Escopo da mini query dinâmica
    .setPosition(3, 16, 0, 0) // Posicionado ao lado (Coluna P/Q)
    .setOption('title', 'Status dos Projetos no Filtro Atual')
    .setOption('isStacked', true)
    .setOption('colors', ["#4472C4", "#ED7D31", "#70AD47"]) // Cores limpas para os status
    .setOption('width', 460)
    .setOption('height', 175)
    .setOption('legend', {position: 'top', textStyle: {fontSize: 10}})
    .setOption('vAxis', {textStyle: {fontSize: 9}})
    .setOption('hAxis', {title: 'Quantidade', textStyle: {fontSize: 9}})
    .build();
    
  abaDash.insertChart(graficoDinamico);

  // Linha de Resultados do Filtro
  abaDash.getRange("A11:F11").merge().setValue("🔍 RESULTADO DO FILTRO EM TEMPO REAL").setFontSize(11).setFontWeight("bold").setFontColor("#1F4E78");
  
  var colResultados = ["Lista/Status", "Nome do Cartão", "Desenhista", "Projetista/Técnico", "Código do Projeto", "Status Real"];
  for (var n = 0; n < colResultados.length; n++) abaDash.getRange(12, n + 1).setValue(colResultados[n]).setBackground("#1F4E78").setFontColor("#FFFFFF").setFontWeight("bold");

  var lLista = String.fromCharCode(65 + cabecalhosNovos.indexOf("Lista"));
  var lCard = String.fromCharCode(65 + cabecalhosNovos.indexOf("Cartão"));
  var lDes = String.fromCharCode(65 + cabecalhosNovos.indexOf("Desenhista"));
  var lProj = String.fromCharCode(65 + cabecalhosNovos.indexOf("Projetista"));
  var lCod = String.fromCharCode(65 + cabecalhosNovos.indexOf("Código do Projeto"));
  var lStat = String.fromCharCode(65 + cabecalhosNovos.indexOf("Status Real"));

  var formulaQuery = '=QUERY(\'' + nomeAbaPrincipal + '\'!A2:Z; "SELECT ' + lLista + ', ' + lCard + ', ' + lDes + ', ' + lProj + ', ' + lCod + ', ' + lStat + ' WHERE 1=1 " & IF(B3="TODOS";"";" AND ' + lDes + ' = \'"&B3&"\' ") & IF(B4="TODOS";"";" AND ' + lStat + ' = \'"&B4&"\' ") & IF(B5="TODOS";"";" AND ' + lLista + ' LIKE \'"&B5&"%\' ") & IF(B6="TODOS";"";" AND ' + lProj + ' = \'"&B6&"\' ") ; 0)';
  abaDash.getRange(13, 1).setFormula(formulaQuery);

  // =========================================================================
  // PASSO 5: ABA DE ANÁLISE DE RESULTADOS (EVOLUÇÃO GLOBAL)
  // =========================================================================
  var abaAnalise = ss.getSheetByName("Análise de Resultados");
  if (!abaAnalise) abaAnalise = ss.insertSheet("Análise de Resultados");
  else {
    var charts = abaAnalise.getCharts();
    for (var i=0; i<charts.length; i++) abaAnalise.removeChart(charts[i]);
    abaAnalise.clear();
  }

  abaAnalise.getRange("A1:N1").merge().setValue("📈 EVOLUÇÃO DE ENTREGAS CONCLUÍDAS - HISTÓRICO COMPLETO")
            .setFontSize(14).setFontWeight("bold").setBackground("#1F4E78").setFontColor("#FFFFFF").setHorizontalAlignment("center").setVerticalAlignment("middle");
  
  abaAnalise.getRange(3, 1).setValue("Desenhista").setBackground("#D9D9D9").setFontWeight("bold");
  for (var m=0; m<12; m++) abaAnalise.getRange(3, m+2).setValue(mesesNome[m]).setBackground("#D9D9D9").setFontWeight("bold");
  abaAnalise.getRange(3, 14).setValue("Total Geral").setBackground("#BCD2EE").setFontWeight("bold");

  var coresEquipe = { "Carlos": "#D9E1F2", "Bruno": "#E2EFDA", "Ana Carla": "#FFF2CC", "Ana Beatriz": "#FCE4D6" };

  var row = 4;
  for (var des in prodMensal) {
    abaAnalise.getRange(row, 1).setValue(des).setFontWeight("bold").setBackground(coresEquipe[des]);
    var somaAno = 0;
    for (var m=0; m<12; m++) {
      var qtdMes = prodMensal[des][m];
      abaAnalise.getRange(row, m+2).setValue(qtdMes);
      somaAno += qtdMes;
    }
    abaAnalise.getRange(row, 14).setValue(somaAno).setBackground("#E6F2FF").setFontWeight("bold");
    row++;
  }

  abaAnalise.getRange(row, 1).setValue("Total por Mês").setFontWeight("bold").setBackground("#BCD2EE");
  for (var m = 0; m < 12; m++) {
    var letraColuna = String.fromCharCode(66 + m);
    abaAnalise.getRange(row, m + 2).setFormula("=SUM(" + letraColuna + "4:" + letraColuna + "7)").setFontWeight("bold").setBackground("#E6F2FF");
  }
  abaAnalise.getRange(row, 14).setFormula("=SUM(N4:N7)").setFontWeight("bold").setBackground("#BCD2EE");

  abaAnalise.getRange(3, 1, 6, 14).setBorder(true, true, true, true, true, true).setHorizontalAlignment("center");

  var coresGrafico = ["#4472C4", "#70AD47", "#FFC000", "#ED7D31"]; 

  var chart = abaAnalise.newChart()
    .setChartType(Charts.ChartType.COLUMN)
    .addRange(abaAnalise.getRange("A3:M7"))
    .setPosition(11, 1, 0, 0)
    .setOption('title', 'Volume Histórico de Entregas Mensais por Desenhista')
    .setOption('isStacked', true)
    .setOption('hAxis', {title: 'Meses de Production'})
    .setOption('vAxis', {title: 'Total de Projetos Concluídos'})
    .setOption('colors', coresGrafico)
    .setOption('width', 1050)
    .setOption('height', 420)
    .setOption('legend', {position: 'right', textStyle: {fontSize: 11, bold: true}})
    .build();
  
  abaAnalise.insertChart(chart);
  abaAnalise.autoResizeColumns(1, 14);
  abaDash.autoResizeColumns(1, 14);

  SpreadsheetApp.getUi().alert("Dashboard e Gráficos Atualizados com Sucesso!");
}

// Auxiliares mantidas sem alteração para estabilidade
function tratarNomeEquipeAux(nomeCompleto) {
  if (!nomeCompleto) return "";
  var n = nomeCompleto.trim().toLowerCase();
  if (n.indexOf("sérgio") !== -1 || n.indexOf("sergio") !== -1) return "Suzano";
  if (n.indexOf("ana carla") !== -1) return "Ana Carla";
  if (n.indexOf("ana beatriz") !== -1) return "Ana Beatriz";
  if (n.indexOf("carlos") !== -1) return "Carlos";
  if (n.indexOf("bruno") !== -1) return "Bruno";
  var partes = n.split(/\s+/);
  return partes[0].charAt(0).toUpperCase() + partes[0].slice(1);
}
function limparCodigoProjetoAux(textoBruto) {
  if (!textoBruto) return "";
  var padraoRegex = /(PROJ-)?AP\d{2}-\d{3}-\d{2}/i;
  var resultado = textoBruto.match(padraoRegex);
  if (resultado) return resultado[0].toUpperCase();
  return textoBruto.split("/")[0].split(" ")[0].trim().toUpperCase();
}
function extrairSubCampoAux(texto, chave, ehData) {
  if (!texto || texto.indexOf(chave) === -1) return "";
  var partes = texto.split("|");
  for (var i = 0; i < partes.length; i++) {
    if (partes[i].indexOf(chave) !== -1) {
      var valor = partes[i].substring(partes[i].indexOf(":") + 1).trim();
      if (ehData && valor.indexOf("T") !== -1) return valor.split("T")[0];
      if (!ehData) return limparCodigoProjetoAux(valor);
      return valor;
    }
  }
  return "";
}
function formatarPraBRAux(dataRaw) {
  if(!dataRaw || dataRaw.indexOf("-") === -1) return "";
  var p = dataRaw.split("-");
  return p[2] + "-" + p[1] + "-" + p[0];
}
function onOpen() {
  SpreadsheetApp.getUi().createMenu('⚙️ Automação Trello')
    .addItem('Atualizar Tudo', 'OrganizarTrelloOficialFinal')
    .addToUi();
}
