# Histórico de versões

O que mudou em cada versão do HaradaER. A numeração segue a seção 13 do
[ARQUITETURA](docs/ARQUITETURA.md): `z` para correções, `y` para funcionalidades novas e `x`
para mudanças que quebram algo que já funcionava.

## 1.7.6 — 2026-12-20

### Corrigido

- **Barra do diálogo de arquivo com os ícones do programa** (ICO-04): no diálogo do Qt, os
  botões voltar, avançar, subir, nova pasta e modos de lista usam ícones desenhados pelo
  HaradaER, na cor do tema.

## 1.7.5 — 2026-12-20

Conferência pela versão 1.3 do guia de interface.

### Corrigido

- **Diálogo de arquivo com ícones e idioma do programa** (ICO-04, IDI-02): onde o sistema não
  oferece diálogo próprio e aparece o do Qt, os rótulos ("Procurar em", "Tipo") ficam no idioma
  escolhido e as pastas e os modelos usam ícones desenhados pelo HaradaER, nas cores do tema.
- **Ordem dos menus** (MEN-02): Exibir vem antes de Organizar, o menu do domínio.

## 1.7.4 — 2026-12-19

Conferência à mão do guia de interface (VER-03) no Linux.

### Corrigido

- **Texto de apoio das Preferências legível** (COR-01): usava o cinza de desabilitado do Qt,
  com contraste de 1,6:1 no tema claro. Agora fica em pelo menos 4,5:1 e segue o tema.
- **Preferências e Atalhos do teclado crescem com a fonte** (ACE-07): com a fonte do sistema em
  200%, os textos de apoio e os nomes dos atalhos não ficam mais cortados.

## 1.7.3 — 2026-12-19

### Corrigido

- **Mensagens da barra de status acessíveis** (DIA-05, ACE-02): as que somem sozinhas ("Salvo
  em …", "Exportado para …", "Você já tem a versão mais recente") ficam pelo menos 5 segundos,
  mais se o texto for longo, e são anunciadas ao leitor de tela. As dicas fixas não são
  anunciadas, para não virar ruído.

## 1.7.2 — 2026-12-19

Conferência pela versão 1.1 do guia de interface; o código de cada regra fica entre parênteses.

### Corrigido

- **Título inteiro nos diálogos** (JAN-06): caixas com texto curto e título longo cortavam o
  título (ex.: "About Hara…"); agora toda caixa e diálogo se alarga até o título caber.
- **Alças mais fáceis de pegar** (EDI-02): as alças de redimensionar e de vértice aceitam o
  clique numa área de 24 px na tela, em qualquer zoom; onde as áreas se cruzam, vale a mais perto.
- **Grade lembrada** (EDI-03): Exibir › Grade fica como foi deixada ao fechar e abrir.
- **Prévias com contraste no tema escuro** (COR-04): a linha ao ligar uma conexão, a caixa ao
  criar um Texto e o vermelho de conexão inválida ficam visíveis sobre o fundo escuro.
- Nomes para leitores de tela na área de desenho, nas abas dos painéis e nos campos de
  Preferências, Atalhos e Manual (ACE-02).

## 1.7.1 — 2026-12-19

Segunda revisão pelo guia de interface (`guias-de-interface/GUIA.md`); o código de cada regra
fica entre parênteses.

### Alterado

- **Avisos de abertura numa faixa dentro da janela** (DIA-05): conexões livres apagadas, textos
  convertidos e tipos de atributo trocados aparecem no alto do desenho, com Fechar aviso, em vez
  de caixas com OK. A faixa segue as cores do tema (ACE-01) e é anunciada aos leitores de tela
  (ACE-02). "Você já tem a versão mais recente" vai para a barra de status.
- **Trocar tipo, Adicionar vértice, Remover vértice e Endireitar linha em Organizar** (MEN-04):
  o que só existia no botão direito também está no menu, e funciona pelo teclado.
- **Busca do Inspetor com Anterior e Próximo** (BUS-03): botões ▲ ▼, Enter, F3 e Shift+F3,
  com contador ("2 de 5").
- **Erro ao abrir explica o que fazer** (DIA-04), sem o texto técnico do sistema em inglês.
- **Conexão com erro ganha um "!"** no meio (ACE-04), além do vermelho; o laranja dos avisos e
  as cores de erro têm contraste suficiente nos dois temas (ACE-03).
- **Faixa de ferramentas é uma parada só no Tab** (TEC-04): as setas, Home e End andam entre as
  ferramentas. A fonte dos nomes acompanha a do sistema (ACE-07).
- **Inspetor vazio explica o que fazer** (JAN-04).
- **Menus em inglês em Title Case** (TXT-01).
- Botões de soltar e fechar dos painéis com 24×24 px (ACE-06); árvores, campos do Propriedades
  e faixa de ferramentas com nome para leitores de tela (ACE-02).

## 1.7.0 — 2026-12-19

Ajustes do guia de interface próprio (`guias-de-interface/GUIA.md`); o código de cada regra
fica entre parênteses.

### Adicionado

- **Setas do teclado movem a seleção** (TEC-04): 1 unidade por toque, ou 10 com Shift ou com a
  grade ligada; cada toque se desfaz com Ctrl+Z. Sem seleção, as setas rolam o desenho, como
  antes.

### Alterado

- **O idioma troca na hora** (CFG-01): escolher outro idioma em Configurações › Preferências
  muda todas as janelas abertas na mesma hora, sem fechar o programa e sem perder o que está
  aberto, inclusive o desfazer. O manual e a lista de atalhos abertos também trocam.
- **Menus cinza quando não se aplicam** (MEN-01): sem nada selecionado, Recortar, Copiar,
  Duplicar, Excluir, Desmarcar tudo, Selecionar do mesmo tipo, Trazer para a frente e Enviar
  para trás ficam cinza no menu, no mesmo lugar; Agrupar e Alinhar pedem dois ou mais;
  Desagrupar, um grupo; Colar, figuras copiadas; Selecionar tudo, um desenho com algo.
- **Reticências** (TXT-02): `…` (um caractere só) no lugar de três pontos em Abrir, Salvar como,
  Exportar desenho e Localizar; sem reticências em Atalhos do teclado (só consulta), Verificar
  atualizações e nos textos de exemplo dos campos de busca.

### Corrigido

- Exportar desenho e Copiar como imagem ficam cinza com o desenho vazio, em vez de avisar
  depois (PRI-05).
- A busca do Inspetor tem rótulo à vista, "Localizar no modelo"; o texto de exemplo dentro do
  campo passa a ser "Nome de um elemento ou texto" (TXT-05).
- O título da janela usa travessão: `modelo.xml — HaradaER` (JAN-01).
- Depois de trocar o idioma, a dica das ferramentas continua mostrando a tecla da Edição
  rápida (TEC-06).
- Os itens dos painéis em Exibir (Inspetor de objetos, Propriedades, Mensagens) ganharam letra
  de acesso nos três idiomas (TEC-03).
- Leitores de tela (ACE-02, ICO-03): as setas da faixa de ferramentas e os botões de soltar e
  fechar dos painéis têm nome e dica no idioma da interface (antes, nomes em inglês do Qt e
  nenhuma dica); as ferramentas são lidas pelo nome completo ("Entidade fraca", e não
  "Ent. fraca"); o campo de zoom e a busca do Inspetor têm nome.

## 1.6.0 — 2026-11-23

### Adicionado

- **Cópia de recuperação** (RF-29): enquanto há alterações não salvas, cada janela grava uma
  cópia do modelo a cada minuto na pasta de dados do programa (no Linux,
  `~/.local/share/HaradaER/recuperacao/`), nunca no arquivo do usuário. A cópia some ao salvar
  ou ao fechar a janela. Se o programa fechar de repente, na próxima abertura ele oferece
  **Recuperar**, **Descartar** ou **Decidir depois** (Esc não apaga nada); o modelo recuperado
  abre como não salvo. O intervalo (1 a 30 minutos, ou Desligada) fica em Configurações ›
  Preferências › Cópia de recuperação e volta a 1 minuto no Restaurar todos os padrões.

## 1.5.2 — 2026-11-19

### Corrigido

- Letras de acesso repetidas nos menus (Alt+letra): em Arquivo, Sair passa à letra **I** e
  Copiar como imagem à **G**; em Editar, Selecionar tudo passa à **S**; em inglês, Duplicate
  passa à **I**. Um teste confere as letras nos três idiomas.
- Nos campos de busca do Inspetor e da janela de Atalhos, **Esc** apaga o que foi digitado (com o
  campo vazio, Esc fecha a janela de Atalhos).
- As caixas de mensagem voltam com os desenhos do Qt (o ponto de interrogação, o aviso), como
  até a 1.4.0. Os botões dos diálogos (Fechar, Salvar, Descartar, Cancelar) continuam só com
  texto.
- Dica do campo de zoom mais curta, começando pelo verbo, como pede o guia da Apple.

## 1.5.1 — 2026-11-19

### Mudado

- **Atalhos que colidiam com os padrões da Apple e do KDE**, agora iguais nos três sistemas:
  Agrupar **Ctrl+Alt+G** e Desagrupar **Ctrl+Alt+Shift+G** (como no Keynote e no Pages);
  Trazer para a frente **Home** e Enviar para trás **End** (como no Inkscape; também
  Ctrl+Alt+Shift+F e Ctrl+Alt+Shift+B, para teclados sem Home e End); Selecionar do mesmo
  tipo **Ctrl+Alt+A** (como o "selecionar iguais" do Figma). No macOS, Ctrl é Cmd e Alt é
  Option.

### Adicionado

- **Editar › Desmarcar tudo** (Ctrl+Shift+A), o atalho padrão da Apple e do KDE.
- Teste que confere os atalhos contra os reservados pela Apple e pelo KDE.

## 1.5.0 — 2026-11-19

### Adicionado

- **Espanhol:** a interface inteira em espanhol, em **Configurações › Preferências** (na primeira
  vez, vale o idioma do sistema), com os botões e diálogos do Qt também em espanhol e os nomes
  padrão dos elementos novos no idioma. Manual `docs/PRIMEROS-PASOS.md`, que vai nos pacotes
  como `PRIMEROS-PASOS.txt`.
- **Menus mais curtos:** Copiar como imagem fica em Arquivo. Menu **Configurações**, antes de
  Ajuda, como no KDE: Tema, Mostrar faixa de ferramentas, Mostrar barra de status, Verificar
  modelo, Avisos de estrutura, Edição rápida e Preferências.
- **Ajuda › Manual do HaradaER** (F1; no macOS, Cmd+?), como no KDE e na Apple: o manual vai
  dentro do pacote e abre numa janela do próprio programa, no idioma escolhido, sem internet,
  com busca (Ctrl+F; Enter e F3 andam nos resultados) e tamanho do texto (Ctrl++,
  Ctrl+-, Ctrl+0). Atalhos do teclado continua
  em Ajuda, sem o F1.
- **Ajuda › Sobre o HaradaER** (versão, licença e repositório), **Ajuda › Trocar o idioma…**
  (como no KDE; abre as Preferências) e **Exibir › Tela cheia** (F11).
- **Os mesmos menus nos três sistemas:** no macOS, Preferências, Sobre e Sair ficam nos mesmos
  menus que no Linux e no Windows, sem ir para o menu do app.
- **Idioma:** na primeira vez, vale a lista de idiomas da interface do sistema (e não o formato
  regional), o que respeita o idioma escolhido para o app no macOS e a variável `LANGUAGE` no
  Linux; o idioma escolhido também vai para o Qt, para os leitores de tela lerem na língua certa.
- Caixas de mensagem e botões dos diálogos só com texto, sem os desenhos do Qt (ponto de
  interrogação, disquete, lixeira, X).
- **Preferências** (Configurações › Preferências, Ctrl+,): só o que muda raramente, numa página:
  idioma, atualizações (verificar ao abrir e verificar agora) e Restaurar todos os padrões, com
  confirmação na própria janela (o idioma e os recentes não mudam).
- **Barra de status:** a contagem de erros e avisos fica sempre à vista, à esquerda, e o clique
  abre o painel Mensagens; o zoom virou um campo onde se digita a porcentagem (Enter aplica,
  Esc desiste).
- **Exibir:** a Grade e os painéis ficam em Exibir.
- **Botão direito** no desenho com as ações sobre a seleção: recortar, copiar, colar, duplicar,
  excluir, trazer para a frente, enviar para trás, agrupar, desagrupar e alinhar, com o atalho
  ao lado; o que não se aplica fica cinza. Clicar num elemento já selecionado mantém a seleção.

## 1.4.0 — 2026-11-15

### Adicionado

- **Atualizar e reiniciar:** o aviso de versão nova atualiza o próprio programa, no Linux, no
  Windows e no macOS. O HaradaER baixa o pacote do sistema, confere o SHA-256, testa a versão nova
  e só então troca a antiga, quando você fechar o programa ou escolher **Reiniciar agora**. Se
  algo falhar, a versão instalada continua como estava. **Baixar** continua disponível.
- No terminal (Linux e macOS): `HaradaER --atualizar`. No Linux, `./instalar.sh --update` faz o
  mesmo.
- Cada versão publica um `SHA256SUMS` com a conferência de cada pacote.

### Alterado

- O workflow de versão recusa uma etiqueta que não bata com a versão do programa e testa a
  atualização de ponta a ponta nos três sistemas antes de publicar.

A atualização automática vale a partir desta versão: quem tem a 1.3.1 ou anterior instala a 1.4.0
à mão uma vez.

## 1.3.1 — 2026-11-06

### Corrigido

- Ajuda › Verificar atualizações dizia "sem internet" com a internet funcionando quando o GitHub
  recusava a consulta (HTTP 403: rate limit exceeded). A API do GitHub aceita só 60 consultas por
  hora de cada IP, e redes que dividem o IP entre muita gente esgotam esse limite. Agora, com o
  limite esgotado, a versão é lida na página de versões, que não tem esse limite.

## 1.3.0 — 2026-11-06

### Adicionado

- **Texto** (tecla `T` na Edição rápida, no fim da faixa de ferramentas): uma caixa de texto de
  várias linhas para observações no desenho, gravada como a Área de Texto do TerraER, que continua
  abrindo o arquivo. Um clique cria uma caixa de 120 × 60; arrastar dá o tamanho. Enter quebra a
  linha, Ctrl+Enter ou clicar fora confirma, Esc cancela. A largura só muda pelas alças; a altura
  cresce conforme o texto. Duplo clique edita, e apagar todo o texto exclui o Texto.
- **Markdown no Texto** (CommonMark): títulos `#` a `######`, `*itálico*`, `**negrito**`, listas
  (`-`, `1.`, com sublistas), listas de tarefas (`- [ ]`, `- [x]`, do GitHub; Ctrl+clique na caixinha marca ou desmarca), links
  (`[texto](url)`, `<url>`; Ctrl+clique abre no navegador), código em linha e em bloco (em fonte
  monoespaçada) e escape com `\`.
  Cada Enter é uma linha nova. No editor, Ctrl+B e Ctrl+I põem os marcadores em volta da seleção.
  O arquivo guarda o texto com os marcadores, e o TerraER os mostra como foram digitados.
- O Localizar (Ctrl+F) procura também dentro dos Textos, sem os marcadores do Markdown.
- Nova dependência: markdown-it-py 4.2.0 (com o mdurl 0.1.2), ambas MIT, incluídas nos pacotes.
- O pacote do macOS passa a ser gerado e testado no macOS 15 (o GitHub aposentou a máquina do
  macOS 14). O macOS 14 continua indicado como mínimo, mas sem conferência automática.

### Alterado

- Os textos soltos do TerraER (Texto, Papel e negrito) viram Texto ao abrir um arquivo e ao colar,
  no mesmo lugar e com a mesma fonte; um aviso diz quais foram convertidos. Se o texto tiver
  caracteres de Markdown que mudariam a aparência, eles ganham `\` (`1. item` vira `1\. item`).
  Os nomes dos elementos não mudam, e o arquivo em disco só muda quando você salvar.
- O texto da Área de Texto passa a quebrar pela largura da caixa, como no TerraER.

## 1.2.2 — 2026-10-30

A 1.2.1 não foi publicada: os testes do lançamento falharam com o pytest 9.2, e a correção
saiu nesta versão.

### Removido

- A conexão livre: ela não tem significado no modelo ER, e o TerraER 3.14 não tem ferramenta
  para criá-la. Saiu da barra de ferramentas, do painel de propriedades e da tecla `C` da Edição
  rápida.

### Alterado

- Ao abrir um arquivo com conexões livres (do TerraER ou de versões anteriores do HaradaER), elas
  são apagadas, também dentro de grupos, e um aviso diz quantas eram e entre quais elementos. O
  arquivo em disco só muda quando você salvar, e o TerraER continua abrindo o arquivo salvo.
  Colar também descarta as conexões livres.

## 1.2.0 — 2026-10-25

Versão em avaliação: a Edição rápida e a troca de tipo podem mudar nas versões 1.2.x, conforme o
uso mostrar o que manter, ajustar ou tirar.

### Adicionado

- Editar › Edição rápida (Ctrl+Shift+E, ou o botão na barra de status): atalhos de uma tecla para
  as ferramentas, uma letra por família (E entidade, R relacionamento, A atributo, G
  generalização, 1 e N participação, L ligação de atributo, H herança, C conexão, V selecionar).
  Repetir a letra passa ao próximo tipo da família, e Shift + a letra volta. O programa lembra se
  o modo estava ligado.
- Com a Edição rápida ligada:
  - a ferramenta continua ativa depois de criar (Shift + clique inverte);
  - Espaço cria o elemento da ferramenta onde está o mouse;
  - com dois elementos selecionados, a tecla de uma conexão liga os dois na hora, ou a barra de
    status diz por que o par não aceita;
  - A com uma entidade ou um relacionamento selecionado cria um atributo já ligado a ele;
  - com Selecionar ativo, a letra da família do elemento selecionado troca o tipo dele (A num
    atributo o faz virar chave).
- Clique direito num elemento › Trocar tipo: troca o tipo dentro da família (atributo, entidade,
  relacionamento, generalização), com qualquer ferramenta ativa. Ficam o lugar, o nome e as
  conexões; quando o tipo novo perde o tipo SQL ou a instrução SQL, o programa pergunta antes.
- Ajuda › Atalhos do teclado (F1): todos os atalhos, com busca. A mesma lista está nos manuais.

## 1.1.2 — 2026-10-22

### Corrigido

- O aviso de versão nova não funcionava no executável do Linux fora do Ubuntu (Arch, Fedora) e,
  provavelmente, no macOS: a conexão segura com o GitHub não achava os certificados do sistema.
- Quando a verificação pedida em Ajuda falha, a mensagem mostra também o motivo técnico.
- Publicar uma pré-versão não tira mais a versão final da página Releases (a `v1.1.2-rc2`
  tirou a 1.1.1, e o aviso de versão nova ficou sem resposta até a 1.1.2).

## 1.1.1 — 2026-10-22

### Corrigido

- O HaradaER passa a ser distribuído sob a GPLv3 (arquivo `LICENSE`).
- Os pacotes deixam de levar o teclado virtual do Qt (só GPLv3), o Qt Quick, o Qml e o QtPdf, que
  o programa não usa; ficam menores.
- `AVISOS-DE-LICENCA.txt` com todas as bibliotecas incluídas e os textos completos das licenças.
- Ao arrastar um elemento junto com conexões selecionadas, as dobras dessas conexões acompanham
  o movimento (antes ficavam paradas e a linha entortava).

## 1.1.0 — 2026-10-22

### Adicionado

- Menu Ajuda › Relatar um problema e Ajuda › Sugerir uma melhoria: abrem no navegador a página
  de nova issue do GitHub, já com a versão, o sistema e o idioma preenchidos. Nada é enviado
  sem que a pessoa confirme.
- Aviso de versão nova: ao abrir, no máximo uma vez por dia, o HaradaER confere no GitHub se há
  versão mais recente e oferece abrir a página de download. Também em Ajuda › Verificar
  atualizações; desliga em Ajuda › Verificar ao abrir.

## 1.0.1 — 2026-10-22

### Corrigido

- O app do macOS mostrava a versão 0.0.0 em "Obter informações"; agora mostra a versão certa.
- O zip do macOS extrai os arquivos direto, sem a pasta `pacote/`, como os do Linux e do Windows.

## 1.0.0 — 2026-10-22

Primeira versão.

### Adicionado

- Modelagem Entidade-Relacionamento com o arquivo `.xml` do TerraER 3.14: abre e salva
  modelos que o TerraER também abre.
- Entidades, relacionamentos, atributos, entidades associativas, generalizações e as conexões
  entre eles, com desfazer e refazer, copiar e colar, alinhamento e organização.
- Avisos de estrutura no desenho e no painel Mensagens (Exibir › Avisos de estrutura).
- Exportação do desenho em PNG e PDF.
- Interface em português e em inglês (Exibir › Idioma), começando pelo idioma do sistema.
- Tema claro, escuro ou do sistema.
- Pacotes para Linux, Windows e macOS, sem precisar de Python, com o manual de cada sistema em
  português (`PRIMEIROS-PASSOS.txt`) e em inglês (`GETTING-STARTED.txt`).
