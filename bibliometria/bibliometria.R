# =====================================================================================
# P2 refeita - Finanças do Setor Público (UnB) - Estudo bibliométrico com bibliometrix
# Tema: repartição de receitas tributárias entre governos subnacionais (critérios de partilha,
#       origem x destino, equalização), base para o artigo sobre a cota-parte do IBS na Bahia.
#
# Gera, no formato da Tabela 1 de Baker, Larcker e Wang (2022, JFE):
#   tabelas/tabela1_bibliometria.tex   (Overleaf)  e  resultados_bibliometria/*.csv
#   figuras/figura_producao_anual.png
#   resultados_bibliometria/resumo_biblioAnalysis.txt e triagem_mais_citados.csv
#
# COMO RODAR (a busca já foi feita em 15/11/2026 e exportada em scopus_reparticao.bib, 481 registros)
#   1) Deixe este script e o arquivo scopus_reparticao.bib na mesma pasta.
#   2) No RStudio: abra este script; menu Session > Set Working Directory > To Source File Location.
#   3) Clique em "Source". Na 1.ª vez ele instala os pacotes (pode levar alguns minutos).
#   4) Envie de volta a pasta resultados_bibliometria (compactada) e as pastas tabelas/ e figuras/.
#
# COMO A BUSCA FOI FEITA
# 1) Entre na Scopus pelo Periódicos CAPES (acesso CAFe UnB) > Advanced document search e cole:
#
#    TITLE-ABS-KEY ( ( "revenue sharing" OR "tax sharing" OR "shared tax*" OR "intergovernmental transfer*"
#      OR "intergovernmental grant*" OR "fiscal equali?ation" OR "equali?ation grant*" OR "equali?ation transfer*"
#      OR "destination principle" OR "origin principle" ) AND ( municipal* OR "local government*" OR subnational
#      OR "sub-national" ) ) AND PUBYEAR > 2015 AND PUBYEAR < 2027 AND ( LIMIT-TO ( DOCTYPE , "ar" ) )
#
#    Anote a DATA da busca e o número de resultados.
# 2) Marque "Select all" (todos os resultados, não só a página) > Export > BibTeX, marcando TODAS as
#    informações (citation, bibliographical, abstract & keywords, funding, other). Se passar de 2.000
#    registros, exporte em partes por faixa de anos (ex.: 2016-2020 e 2021-2026) e liste os arquivos abaixo.
# 3) Salve o(s) .bib em data/bibliometria/ com o nome scopus_reparticao.bib (ou ajuste ARQ_SCOPUS).
# 4) No RStudio: abra este script e clique em "Source". Na 1a vez ele instala os pacotes.
#    Para explorar e tirar prints extras: library(bibliometrix); biblioshiny()  -> carregue o mesmo .bib.
# =====================================================================================

pacotes <- c("bibliometrix", "dplyr", "tidyr", "ggplot2")
faltam <- pacotes[!pacotes %in% rownames(installed.packages())]
if (length(faltam)) install.packages(faltam)
library(bibliometrix); library(dplyr); library(tidyr); library(ggplot2)

# ------------------------------------------------------------------ parâmetros
DATA_BUSCA <- "2026-11-15"                         # data da exportação da Scopus (481 registros)
ANO_MIN <- 2016; ANO_MAX <- 2026                   # dez anos completos + o ano corrente (parcial)
ARQ_SCOPUS <- c("scopus_reparticao.bib")            # na mesma pasta do script
EXPRESSAO <- paste0(
  "(\"revenue sharing\" OR \"tax sharing\" OR \"shared tax*\" OR \"intergovernmental transfer*\" OR ",
  "\"intergovernmental grant*\" OR \"fiscal equali?ation\" OR \"equali?ation grant*\" OR \"equali?ation transfer*\" OR ",
  "\"destination principle\" OR \"origin principle\") AND (municipal* OR \"local government*\" OR subnational OR \"sub-national\")")

if (!any(file.exists(ARQ_SCOPUS))) {
  message("Escolha o arquivo .bib exportado da Scopus na janela que vai abrir...")
  ARQ_SCOPUS <- file.choose()
  setwd(dirname(ARQ_SCOPUS))                       # as saídas ficam na pasta do .bib
}
OUT <- "resultados_bibliometria"
dir.create(OUT, recursive = TRUE, showWarnings = FALSE)

# ------------------------------------------------------------------ leitura (bibliometrix)
M <- convert2df(ARQ_SCOPUS[file.exists(ARQ_SCOPUS)], dbsource = "scopus", format = "bibtex")
n_bruto <- nrow(M)
M$PY <- suppressWarnings(as.integer(M$PY))
manter <- grepl("ARTICLE", toupper(M$DT)) & !grepl("REVIEW|CONFERENCE|PROCEEDINGS", toupper(M$DT)) &
          !is.na(M$PY) & M$PY >= ANO_MIN & M$PY <= ANO_MAX
M <- M[manter, ]                                   # subset em R base preserva os atributos do bibliometrix
n_final <- nrow(M)
saveRDS(M, file.path(OUT, "base_bibliometrica.rds"))

# ------------------------------------------------------------------ classificação (título, resumo, palavras-chave)
txt <- toupper(paste(M$TI, M$AB, M$DE, M$ID))
# (2) artigos que discutem CRITÉRIOS de repartição: fórmula, origem/destino, valor adicionado, população,
#     necessidade ou capacidade fiscal
RX_CRITERIO <- paste0("FORMULA|ALLOCATION CRITERI|DISTRIBUTION CRITERI|SHARING RULE|ALLOCATION RULE|",
                      "ORIGIN PRINCIPLE|DESTINATION PRINCIPLE|ORIGIN-BASED|DESTINATION-BASED|DERIVATION|",
                      "VALUE ADDED|VALUE-ADDED|POPULATION-BASED|PER CAPITA ALLOCATION|FISCAL NEED|",
                      "EXPENDITURE NEED|FISCAL CAPACITY")
M$criterio <- grepl(RX_CRITERIO, txt)
# (4) artigos sobre o Brasil
M$brasil <- grepl("BRAZIL|BRASIL", txt)

# ------------------------------------------------------------------ Tabela 1 (formato Baker et al., 2022)
cont <- sort(table(M$SO), decreasing = TRUE)
corte <- cont[min(10, length(cont))]                 # empates no 10.º lugar entram todos
top10 <- names(cont[cont >= corte])
tab <- M %>%
  mutate(Periodico = ifelse(SO %in% top10, tools::toTitleCase(tolower(SO)), "Demais periódicos")) %>%
  group_by(Periodico) %>%
  summarise(Todos = n(), Criterios = sum(criterio), Brasil = sum(brasil), .groups = "drop") %>%
  arrange(Periodico == "Demais periódicos", desc(Todos), Periodico)
tab <- bind_rows(tab, tibble(Periodico = "Total", Todos = sum(tab$Todos),
                             Criterios = sum(tab$Criterios), Brasil = sum(tab$Brasil)))
tab$Proporcao <- gsub(".", ",", sprintf("%.1f%%", 100 * tab$Criterios / tab$Todos), fixed = TRUE)
tab <- tab[, c("Periodico", "Todos", "Criterios", "Proporcao", "Brasil")]
write.csv(tab, file.path(OUT, "tabela1_artigos_por_periodico.csv"), row.names = FALSE, fileEncoding = "UTF-8")

anual <- M %>% count(PY, criterio) %>% pivot_wider(names_from = criterio, values_from = n, values_fill = 0)
write.csv(anual, file.path(OUT, "producao_anual.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(M[, intersect(c("AU", "PY", "TI", "SO", "DI", "TC", "criterio", "brasil"), names(M))],
          file.path(OUT, "artigos_classificados.csv"), row.names = FALSE, fileEncoding = "UTF-8")

data_br <- tryCatch(format(as.Date(DATA_BUSCA), "%d/%m/%Y"), error = function(e) DATA_BUSCA)
ano_parcial <- suppressWarnings(as.integer(substr(DATA_BUSCA, 1, 4)))
nota <- sprintf(paste0(
  "Nota: a tabela resume os artigos de periódicos publicados entre %d e %d sobre repartição de receitas e ",
  "transferências a governos subnacionais. Busca na Scopus em %s, nos campos título, resumo e palavras-chave, com a ",
  "expressão %s, restrita a artigos. A busca retornou %d artigos no período. A coluna (1) traz todos os artigos; a (2), ",
  "os que discutem critérios de repartição (fórmula, origem ou destino, valor adicionado, população, necessidade ou ",
  "capacidade fiscal); a (3), a participação de (2) em (1); a (4), os que tratam do Brasil. Classificação pelos termos ",
  "presentes no título, no resumo ou nas palavras-chave. Linhas: os periódicos com mais artigos (dez primeiros e empatados); os demais estão ",
  "agregados.%s Processamento: bibliometrix (Aria e Cuccurullo, 2017)."),
  ANO_MIN, ANO_MAX, data_br, EXPRESSAO, n_final,
  if (!is.na(ano_parcial) && ano_parcial == ANO_MAX) sprintf(" %d é ano parcial.", ANO_MAX) else "")
writeLines(nota, file.path(OUT, "tabela1_nota.txt"), useBytes = TRUE)

# ------------------------------------------------------------------ Tabela 1 em LaTeX
esc <- function(x) gsub("([&%$#_{}])", "\\\\\\1", as.character(x))
linhas <- apply(tab, 1, function(r) paste(esc(trimws(r)), collapse = " & "))
k <- length(linhas)
tex <- c(
  "\\begin{table}[H]", "\\centering\\footnotesize\\setlength{\\tabcolsep}{4pt}",
  sprintf("\\caption{Critérios de repartição na literatura sobre transferências e partilha de receitas com governos subnacionais, por periódico (%d--%d)}", ANO_MIN, ANO_MAX),
  "\\label{tab:bibliometria}", "\\begin{threeparttable}", "\\begin{tabular}{lcccc}", "\\toprule",
  " & (1) & (2) & (3) & (4) \\\\",
  " & Todos os & Critérios de & (2)/(1) & Sobre o \\\\",
  "Periódico & artigos & repartição & (\\%) & Brasil \\\\", "\\midrule",
  paste0(linhas[-k], " \\\\"), "\\midrule", paste0(linhas[k], " \\\\"),
  "\\bottomrule", "\\end{tabular}",
  "\\begin{tablenotes}[flushleft]\\footnotesize", paste0("\\item ", esc(nota)), "\\end{tablenotes}",
  "\\end{threeparttable}", "\\end{table}")
dir.create("tabelas", showWarnings = FALSE)
writeLines(tex, "tabelas/tabela1_bibliometria.tex", useBytes = TRUE)

# ------------------------------------------------------------------ Figura: produção anual
fig <- M %>% mutate(grupo = ifelse(criterio, "Critérios de repartição", "Demais artigos")) %>% count(PY, grupo)
g <- ggplot(fig, aes(PY, n, fill = grupo)) + geom_col(width = 0.75) +
  scale_fill_manual(values = c("Critérios de repartição" = "#eb6834", "Demais artigos" = "#2a78d6"), name = NULL) +
  scale_x_continuous(breaks = ANO_MIN:ANO_MAX) +
  scale_y_continuous(expand = expansion(mult = c(0, 0.08))) +
  labs(x = "Ano de publicação", y = "Artigos por ano",
       caption = sprintf("Fonte: Scopus, busca em %s. Elaboração própria com bibliometrix.", data_br)) +
  theme_minimal(base_size = 11) +
  theme(legend.position = "top", panel.grid.major.x = element_blank(), panel.grid.minor = element_blank())
ggsave(file.path(OUT, "figura_producao_anual.png"), g, width = 8, height = 4, dpi = 300)
dir.create("figuras", showWarnings = FALSE)
file.copy(file.path(OUT, "figura_producao_anual.png"), "figuras/figura_producao_anual.png", overwrite = TRUE)

# ------------------------------------------------------------------ resumo do bibliometrix (autores, países, fontes)
res <- biblioAnalysis(M, sep = ";")
sink(file.path(OUT, "resumo_biblioAnalysis.txt")); summary(res, k = 15, pause = FALSE); sink()

# ------------------------------------------------------------------ mapa temático (palavras-chave dos autores)
# Agrupa as palavras-chave em temas pela coocorrência e os posiciona por centralidade (ligação com os
# demais temas) e densidade (desenvolvimento interno): mostra onde os critérios de partilha estão no campo.
n_temas <- NA
tm <- tryCatch(thematicMap(M, field = "DE", n = 250, minfreq = 5, size = 0.5, n.labels = 3, repel = TRUE),
               error = function(e) { message("thematicMap não rodou: ", conditionMessage(e)); NULL })
if (!is.null(tm)) {
  n_temas <- length(unique(tm$clusters$groups))
  tryCatch({
    gm <- tm$map + labs(caption = sprintf("Fonte: Scopus, busca em %s. Mapa temático do bibliometrix (palavras-chave dos autores).", data_br))
    ggsave(file.path(OUT, "figura_mapa_tematico.png"), gm, width = 8, height = 6, dpi = 300)
    file.copy(file.path(OUT, "figura_mapa_tematico.png"), "figuras/figura_mapa_tematico.png", overwrite = TRUE)
  }, error = function(e) message("não foi possível salvar o mapa: ", conditionMessage(e)))
  write.csv(tm$clusters, file.path(OUT, "mapa_tematico_temas.csv"), row.names = FALSE, fileEncoding = "UTF-8")
  write.csv(tm$words, file.path(OUT, "mapa_tematico_palavras.csv"), row.names = FALSE, fileEncoding = "UTF-8")
}
pal <- tableTag(M, Tag = "DE")
write.csv(data.frame(palavra = names(pal), artigos = as.integer(pal))[1:40, ],
          file.path(OUT, "palavras_chave_mais_frequentes.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ------------------------------------------------------------------ lista para triagem das referências
cit <- M %>% transmute(autores = AU, ano = PY, titulo = TI, periodico = SO, doi = toupper(DI),
                       citacoes = suppressWarnings(as.numeric(TC)), criterio, brasil) %>% arrange(desc(citacoes))
write.csv(cit, file.path(OUT, "triagem_mais_citados.csv"), row.names = FALSE, fileEncoding = "UTF-8")

# ------------------------------------------------------------------ registro de execução (comprova o uso do pacote)
log <- c(sprintf("Execução: %s", format(Sys.time(), "%Y-%m-%d %H:%M:%S")),
         sprintf("Versão do bibliometrix: %s", as.character(packageVersion("bibliometrix"))),
         sprintf("Arquivo(s) lido(s): %s", paste(ARQ_SCOPUS, collapse = "; ")),
         sprintf("Registros lidos por convert2df: %d", n_bruto),
         sprintf("Artigos %d-%d após o filtro: %d", ANO_MIN, ANO_MAX, n_final),
         sprintf("Artigos sobre critérios de repartição: %d", sum(M$criterio)),
         sprintf("Artigos sobre o Brasil: %d", sum(M$brasil)),
         sprintf("Brasil e critérios: %d", sum(M$brasil & M$criterio)),
         sprintf("Temas no mapa temático: %s", n_temas))
writeLines(log, file.path(OUT, "log_execucao.txt"), useBytes = TRUE)
writeLines(capture.output(sessionInfo()), file.path(OUT, "sessionInfo.txt"), useBytes = TRUE)

cat("\nRegistros lidos:", n_bruto, "| artigos 2016-2026:", n_final, "\n")
print(tab)
cat("\n", nota, "\n")
cat("\nPronto. Envie as pastas", OUT, "e figuras (compactadas).\n")
