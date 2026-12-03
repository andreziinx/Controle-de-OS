# Controle de Manutenção (PWA)

Aplicativo de ordens de serviço, calendário, estoque e compras da equipe de manutenção.
Roda como site/PWA instalável e sincroniza pelo Supabase.

## Arquivos

- `index.html` — telas (login, início, OS, calendário, perfil, estoque, compras).
- `style.css` — aparência.
- `script.js` — toda a lógica do app (carregado por último).
- `supabase.js` — sincronização com o banco (carregado antes do `script.js`).
- `pwa.js` — cartão de instalação e registro do service worker.
- `sw.js` — cache offline.
- `supabase.sql` — tabelas e políticas a colar no Supabase.

## Regras de trabalho neste projeto

- O `script.js` tem cerca de 4.500 linhas. **Nunca reescrever o arquivo inteiro**:
  usar edições pontuais (substituir um trecho exato) e conferir o trecho depois.
- Depois de qualquer edição, checar a sintaxe antes de entregar.
- Uma função com nome repetido no mesmo arquivo sobrescreve a anterior. Já houve
  esse problema com `estBaixo`/`estAbaixo` (nomes diferentes, regras diferentes).
- Não há Git no computador: não existe desfazer automático. Fazer cópia do
  arquivo antes de mudanças grandes.
- **Nunca editar arquivos via PowerShell** (`Get-Content`/`Set-Content` com
  `-replace` em massa). Isso já esvaziou o `script.js` uma vez. Usar sempre
  `edit_file` (trecho exato) e conferir o resultado com `read_file`.
- O histórico da conversa guarda o texto original dos arquivos lidos; em caso de
  perda, o `script.js` pode ser recuperado dele.

## Erros já corrigidos (não repetir)

- `kpi` existia duas vezes (assinaturas diferentes): a segunda apagava a primeira e
  os números dos relatórios de OS/estoque saíam trocados. A versão do relatório de
  estoque agora se chama `kpiCard` (local, dentro de `abrirRelEstoque`).
- `kvGet` e `abrirDB` podiam nunca responder (IndexedDB com erro/`onblocked`), o que
  deixava a inicialização parada na tela de login. Agora sempre caem no plano B
  (localStorage) ou devolvem vazio.
- Ajuste de contagem de inventário (`t: "ajuste"`) aparecia como entrada no relatório
  de movimentação e com o sinal invertido: `movimentosEstoque` e `movimentosDe`
  tratam o ajuste com o sinal gravado. O motivo vazio agora vira texto
  (`motivoMov`), não "undefined".
- `resumoCompras()` passou a devolver `aguardando` (o perfil usava `r.caminho`, que
  não existia na contagem "A comprar").
- Aviso "Nova OS para você" não depende mais do prazo (antes, uma OS designada para
  daqui a mais de 2 dias não avisava o técnico).

## Regras da conexão com o banco (supabase.js)

- **Nada é enviado antes de uma leitura bem-sucedida** (`sbOnline`). Sem isso, um
  aparelho sem internet podia subir dados velhos por cima dos de outro aparelho.
- Leitura paginada de 1000 em 1000 (`sbLerTabela`): o Supabase corta a resposta em
  1000 linhas; sem paginar, dados sumiam quando a lista crescia.
- `sbLerTabela` e todas as listas vindas do servidor passam por `sbLista()`
  (garante array), e `sbMapa` ignora registro sem `id`.
- Falha de rede é silenciosa (só liga o ícone de nuvem vermelha) e tenta de novo;
  falha de permissão/schema mostra o motivo em `sbMotivoErro`.
- Cada lote enviado é marcado em `sbSnap` logo após o `upsert`; se o envio falhar no
  meio, o que já subiu não é reenviado.
- Erro de bucket de fotos é avisado **uma vez** (`sbAvisouBucket`) e não impede a
  sincronização do resto.
- `sbAtualizar` não sobrescreve a tela quando o servidor devolve equipe vazia
  (`if (!usuarios.length) return`).
- Evento `online` do navegador dispara `sbAtualizar()` na hora.
- **Não há indicador de conexão no topo** (removido a pedido do usuário: poluía a
  tela inicial). `atualizarSinc()` existe só para manter o antigo `#sinc` escondido.
  O diagnóstico fica em **Perfil > Dados e backup > Conexão com o banco**
  (`abrirDadosConexao`), com o botão **Testar agora** (`testarConexao`), que lê uma
  linha de cada tabela e mostra o motivo de qualquer falha.
- Avisos de conexão continuam aparecendo como `toast` quando algo dá errado (falha
  de permissão/schema e bucket de fotos ausente, este último uma vez só).
- Em telas estreitas o topo fica apertado: o `.topo-textos` tem `flex:1` e espremia
  os botões. Por isso nada de ícone extra no meio — só o sino (42x42) e o avatar.
- Ao publicar mudanças em `supabase.js` (ou em qualquer arquivo em cache), subir
  `VERSAO` no `sw.js` (atual: v31), senão o app instalado continua com o arquivo antigo.

## Estado do banco (conferido)

- Projeto: `llmwmqmkqhwjvilkpseq`. Tabelas `ordens`, `usuarios`, `eventos`,
  `avisos`, `estoque`, `compras` e `config` existem e respondem.
- **O bucket `fotos` NÃO existe**: as fotos ficam em base64 neste aparelho até o
  `supabase.sql` ser rodado no SQL Editor (a parte do Storage cria o bucket).
- Avisos que apontavam para OS apagadas foram removidos do banco.

## Observações conhecidas

- A pasta `icons/` **existe** e já tem `icon-192.png`, `icon-512.png`,
  `icon-maskable-512.png`, `apple-touch-icon.png` e `favicon-32.png` (o app instala
  com o ícone certo).

## Compartilhar OS

- WhatsApp (texto): `compartilharOS`/`resumoOS`; PDF: `pdfOS`/`pdfMontarOS` (jsPDF 2.5.1 via cdnjs, carregado no `index.html`).
- Quem pode compartilhar: líder em qualquer OS, técnico nas suas (`podeCompartilharOS`), em qualquer status.
- Botão de compartilhar: só PDF (`pdfOS`); o texto para WhatsApp (`compartilharOS`) ficou sem botão.
- Assinatura do técnico: campo `assinatura` da OS (JPEG pequeno em base64). Quadro no formulário (`sigForm`, só técnico) e na tela da OS (`sigSheet`); funções `sigIniciar`/`sigLimpar`. Sai na caixa "Fim do Trabalho" do PDF.
- Fotos no PDF (celular): `pdfCarregarImagem` tentava desenhar a foto no canvas e, se o
  navegador bloqueasse (arquivo vindo do cache do service worker ou foto ainda não baixada),
  entrava uma caixa vazia sem avisar. Agora **toda foto que é link é baixada e lida como
  base64** (`pdfFotoBase64`, fetch com `cache: "no-store"`) antes de ser desenhada; só depois
  tenta o link direto. Se ainda falhar, a caixa mostra "foto nao carregou" e um aviso
  (`toast`) conta quantas ficaram fora. Era o caso do celular: o link do Supabase desenhava
  no canvas, mas o `toDataURL` estourava ("Tainted canvases may not be exported") em silêncio
  e o PDF saía sem as fotos. A tela da OS avisa que as fotos vão no botão **Compartilhar PDF**.
- Bibliotecas de fora (jsPDF e supabase-js) no `index.html` usam `defer`: se uma delas
  demorar ou falhar, o `script.js` roda do mesmo jeito (antes um erro ali parava tudo).
- Hora da OS: campo `concluidaHora` ("HH:MM"), gravado ao finalizar (`finalizarOS`) e ao registrar serviço de campo. OS antigas não têm hora; o PDF mostra só a data nelas (`fmtDataHoraOS`).

## OS aberta pelo técnico (revisão de 11/11)

- **"Minhas" voltava ligado**: `iniciarSessao` e `salvarOS` deixam `soMinhas = false`,
  então a lista mostra as OS dos colegas (somente leitura). `passa()` continua
  escondendo as dos outros quando o chip "Minhas" está ligado.
- **OS do técnico nasce EM ANDAMENTO** (decisão de 11/11, substitui a caixinha
  "Abrir esta OS agora"): `salvarOS` grava `status: "andamento"` + `aberta`/`abertaHora`
  e `data` = hoje; `concluida`/`concluidaHora` só entram em `finalizarOS`. O botão do
  formulário diz **Abrir OS** e a descrição do problema é opcional (o serviço realizado
  é cobrado depois, ao finalizar, na tela da OS). O bloco "Registrar serviço feito /
  Designar a outro técnico" (`#cModo`, `#segModo`, `setModoDesig`) saiu da tela do
  técnico; `modoDesig` continua existindo (falso) para o código do líder. O cartão
  `#cAndamento` agora é só explicativo (sem checkbox).
- **Fluxo**: técnico abre a OS → fica em "Em andamento" → entra em **Minhas** → abre a
  OS → confere fotos/materiais/assinatura → **Finalizar OS**.
- **Aviso ao líder**: `avisarLideres(acao, o, op)` avisa todo `papel === "admin"`
  (menos quem fez a ação) ao criar/designar/finalizar OS. Na **exclusão** o líder
  também é avisado mesmo quando foi ele quem apagou (`excluirOS` chama com
  `{ semExcluir: false }`). O aviso entra em `avisos` (sino, notificação e lista).
  Aviso de OS excluída usa `tipo: "av"` em `alertas()` (a OS já não existe, então
  não deve chamar `abrirOS`).
- **Designar a outro técnico continua no formulário do técnico** (`#cModo`, `#segModo`,
  `setModoDesig`): botão "Abrir OS para mim" (padrão, fica em andamento) e
  "Designar a outro técnico" (modo do líder: origem `designada`, `status aguardando`,
  avisa líder e técnico). Em `rotulosForm` o botão diz "Designar OS" nesse modo.
- `notificarSistema` guarda em `mc_n_<sessao>_<dia>_os` as OS já notificadas no dia,
  para o pop-up de abrir/finalizar/excluir não repetir a cada sincronização.
- **Técnico edita e exclui a própria OS de campo em andamento**: `podeEditar`,
  `excluirOS` (técnico só apaga `origem === "campo"` e `tecId === sessao`; OS
  finalizada com assinatura só o líder apaga). Botões **Editar OS**, **Finalizar OS**
  e **Excluir** na tela da OS; fotos, materiais e assinatura liberados no "andamento".
- `finalizarOS` não sobrescreve `concluida`/`concluidaHora` se já existirem.
- Ao criar OS o app agora avisa: o líder (OS de campo) e o técnico escolhido (designada).
- **Exclusão não chegava ao servidor**: `sbCarregar` só salvava o retrato (`sbSnap`)
  no fim; quando caía no plano B ele ficava vazio e o app reenviava tudo, nunca
  apagando no banco. Agora o retrato é montado em `sbCarregarDeVerdade` e no
  `iniciarApp` do `script.js` (logo após `normalizar()`), e `sbEnviar` espera a
  leitura terminar (`sbTravaLida`).
- **Tela de carregamento travada**: `sbCarregar` desiste da espera em 9 s e abre com
  os dados do aparelho (`sbLento`; se a leitura terminar depois, atualiza a tela).
  `iniciarApp(r)` no `script.js` concentra a abertura e tem plano B em caso de erro.
- `sw.js` está na **v31** (v30 → v31: no perfil do colega só aparecem as conquistas ganhas,
  sem progresso e sem "Próximos objetivos"; o nível das conquistas virou selo `conq-selo-nivel`).
  Antes: v29 → v30 (perfil do colega com foto e nível); v28 → v29 (barra de EXP e nível
  do perfil); v27 → v28 (Ranking do mês com meses passados); v26 → v27 (Acesso no perfil).
  Cópias antigas (`script.backup-*.js`, `supabase.backup-*.js`) foram apagadas da pasta;
  guardadas fora do projeto em `Desktop\Backup-Controle-de-OS`.

## Perfil do colega (toque no nome/ranking)

- `abrirConquistas(id)` (toque no ranking, no pódio ou em "Ver todas as conquistas")
  abre uma folha com: **foto** (`avatarHTML` com a classe `perfil-aberto-av`; sem foto
  mostra a inicial), nome, função, **selo "Nível N"**, a **barra de EXP** do perfil
  (`expDe`), os 3 números, o selo do nível de conquistas e **só as conquistas já
  ganhas** (agrupadas por categoria; categoria sem conquista não aparece).
- **Não mostrar progresso** nessa folha: nada de "12 de 25", barra de conquista nem
  "Próximos objetivos" (aquele progresso fica só no próprio perfil do técnico).
- Só abre para `papel === "tecnico"` (líder e compras não têm conquistas/EXP).
- Classes CSS: `.perfil-aberto`, `.perfil-nivel-badge`, `.perfil-exp` e `.conq-selo-nivel`.


## Nível do perfil (barra de EXP)

- **Não confundir**: `conqNivel`/`CONQ_NIVEIS` é o nível das CONQUISTAS (soma dos XP
  das conquistas, nomes "Aprendiz...Imortal", com teto). O nível do PERFIL é outro:
  `nivelExp`/`expDe`, sem teto, mostrado no cartão `#expCard` do Perfil.
- EXP por OS finalizada (`expOS`): 10 + 4 no prazo + 3 fotos antes/depois + 2 relatório
  (designada) = 10 a 19. `expTotal(tecId)` soma `osDoTec` (ignora OS com `zerada`).
- Escala (`expDoNivel`): `EXP_BASE = 100` e `EXP_FATOR = 1.45` → 100, 145, 210, 305,
  442, 641, 929, 1.348... O nível não tem limite. Com ~140 EXP/mês: nível 5 em ~9
  meses, nível 10 em ~5 anos, nível 15 em décadas (bem "hard" de propósito).
- `renderExpCard()` só aparece para `papel === "tecnico"` (líder e compras não têm).
  Chamado em `renderPerfil()`.
- `avisarSubiuNivel(tecId, nivelAntes, xpAntes)` abre o modal `#expModal` na tela do
  próprio técnico quando `finalizarOS` faz o nível subir (usa `confeteHTML`).
- "Zerar conquistas e ranking" (`zerarConquistas`) também zera a EXP, porque usa
  `o.zerada` nas OS antigas.
- O cartão de conquistas agora escreve "Conquistas: nível N" para não confundir com o
  nível do perfil.


## Ranking do mês (meses passados)

- Aba **Mês** do ranking (`renderRanking`): setas ← → e uma lista (`rank-mes-nav`)
  para escolher o mês. `rankMes` guarda a escolha ("" = mês atual); `setRankMes(ym)`
  valida e bloqueia mês futuro; `rankMesSel()` cai no mês atual se a escolha for
  inválida. `todosOsMeses()` monta a lista do mês atual até o mês mais antigo com OS
  finalizada (máx. 120). `mesAdd(ym, n)` anda meses; `mesValid` confere "AAAA-MM".
- Faixa `rank-campeao`: `vencedoresMes(mes)` mostra o campeão do mês escolhido
  (empate em pontos e OS divide o título); no mês atual mostra "(até agora)".
- As conquistas "Técnico do mês"/"Tricampeão" continuam usando só meses fechados.
- Para testar sem senha: o `script.js` tenta registrar eventos em elementos que só
  existem no `index.html` (linha do `$("fTitulo").addEventListener`). Se rodar fora do
  `index.html`, rode o teste num `<script>` extra no fim do body, com `$`, `esc`,
  `toast`, `avatarHTML`, `abrirConquistas` e `statsTec` definidos antes do `script.js`.


## Acesso dos membros (troca pelo líder)

- No editor de perfil (`abrirEditor`), quando quem abre é líder e **não** é o próprio
  perfil, aparece o campo **Acesso** (`edPapel`, só no editor) com as mesmas opções do
  cadastro (`PAPEIS`/`opcoesPapel`): Técnico, Compras ou Líder.
- `salvarEditor` grava `u.papel`; se a função da pessoa era a padrão do papel antigo
  (`funcaoPadraoDe`), ela acompanha o novo papel; se era personalizada, é mantida.
- `acessoMudou(u, antes, depois)`: avisa no sino a pessoa afetada e os outros líderes.
- **Nunca deixar a equipe sem líder**: trocar o acesso do único líder ou removê-lo é
  bloqueado com aviso (`salvarEditor` e `removerTecnico`).
- No cadastro de novo membro (`index.html`, `#eqPapel`) as opções continuam escritas
  direto no HTML.


