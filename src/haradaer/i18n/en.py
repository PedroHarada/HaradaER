"""Traduções para o inglês: texto em português -> texto em inglês.

Os nomes dos elementos e conexões seguem os do TerraER em inglês (`Labels_en`), com os termos
usuais do modelo ER onde o do TerraER é estranho ("Multivalue Attribute" -> "Multivalued
attribute"). O `&` marca a letra de atalho do menu; `{nome}` é preenchido pelo programa.
"""

EN: dict[str, str] = {
    # --- elementos (nome padrão ao criar e nome na interface) --------------------------------
    "Entidade": "Entity",
    "Entidade fraca": "Weak entity",
    "Relacionamento": "Relationship",
    "Relacionamento fraco": "Weak relationship",
    "Entidade associativa": "Associative entity",
    "Atributo": "Attribute",
    "Atributo chave": "Key attribute",
    "Chave parcial": "Partial key",
    "Atributo chave parcial": "Partial key attribute",
    "Atributo derivado": "Derived attribute",
    "Atributo multivalorado": "Multivalued attribute",
    "União": "Union",
    "Disjunção": "Disjunction",
    "Sobreposição": "Overlap",
    "Grupo": "Group",
    "característica": "characteristic",
    # --- conexões ----------------------------------------------------------------------------
    'Participação, lado "1"': 'Participation, side "1"',
    'Participação, lado "N"': 'Participation, side "N"',
    'Participação total, lado "1"': 'Total participation, side "1"',
    'Participação total, lado "N"': 'Total participation, side "N"',
    "Ligação de atributo": "Attribute link",
    "Generalização simples": "Simple generalization",
    "Participação opcional em generalização": "Optional participation in generalization",
    "Participação obrigatória em generalização": "Mandatory participation in generalization",
    # --- nomes curtos da faixa de ferramentas -----------------------------------------------
    "Selecionar": "Select",
    "Ent. fraca": "Weak ent.",
    "Relacion.": "Relation.",
    "Rel. fraco": "Weak rel.",
    "Ent. assoc.": "Assoc. ent.",
    "Chave": "Key",
    "Ch. parcial": "Part. key",
    "Derivado": "Derived",
    "Multival.": "Multival.",
    "Sobrepos.": "Overlap",
    "Lado 1": "Side 1",
    "Lado N": "Side N",
    "Total 1": "Total 1",
    "Total N": "Total N",
    "Lig. atrib.": "Attr. link",
    "General.": "General.",
    "Gen. opc.": "Gen. opt.",
    "Gen. obrig.": "Gen. mand.",
    # --- menus -------------------------------------------------------------------------------
    "&Arquivo": "&File",
    "&Novo": "&New",
    "&Abrir…": "&Open…",
    "Abrir &recente": "Open &Recent",
    "&Salvar": "&Save",
    "Salvar &como…": "Save &As…",
    "Exportar &desenho…": "Export &Drawing…",
    "&Fechar": "&Close",
    "Sa&ir": "&Quit",
    "Nenhum arquivo recente": "No recent files",
    "&Limpar lista": "&Clear list",
    "&Editar": "&Edit",
    "&Desfazer": "&Undo",
    "&Refazer": "&Redo",
    "Recor&tar": "Cu&t",
    "&Copiar": "&Copy",
    "C&olar": "&Paste",
    "D&uplicar": "Dupl&icate",
    "E&xcluir": "&Delete",
    "&Selecionar tudo": "Select &All",
    "Selecionar do &mesmo tipo": "Select Same &Kind",
    "&Localizar…": "&Find…",
    "Copiar como ima&gem": "Copy as &Image",
    "&Organizar": "Arran&ge",
    "&Trazer para a frente": "Bring to &Front",
    "&Enviar para trás": "Send to &Back",
    "A&grupar": "&Group",
    "&Desagrupar": "&Ungroup",
    "&Alinhar": "A&lign",
    "À &esquerda": "&Left",
    "Centro &horizontal": "&Horizontal Center",
    "À &direita": "&Right",
    "No &topo": "&Top",
    "Centro &vertical": "&Vertical Center",
    "Na &base": "&Bottom",
    "E&xibir": "&View",
    "&Ampliar": "Zoom &In",
    "&Reduzir": "Zoom &Out",
    "&Tamanho real": "&Actual Size",
    "A&justar à janela": "&Fit to Window",
    "&Verificar modelo": "&Check Model",
    "Avisos de &estrutura": "St&ructure Warnings",
    "Laranja: o que a teoria do modelo ER pede além das ligações (entidade sem chave,"
    " relacionamento com um participante só…)": "Orange: what ER model theory asks for beyond"
    " the links (entity without a key, relationship with a single participant…)",
    "&Grade": "&Grid",
    "&Claro": "&Light",
    "&Escuro": "&Dark",
    "Do &sistema (qt6ct)": "&System (qt6ct)",
    "Idioma": "Language",
    "&Remover vértice": "&Remove Vertex",
    "&Adicionar vértice aqui": "&Add Vertex Here",
    "&Endireitar linha": "&Straighten Line",
    # --- painéis e barra de ferramentas -----------------------------------------------------
    "&Inspetor de objetos": "O&bject Inspector",
    "&Propriedades": "&Properties",
    "&Mensagens": "&Messages",
    "Inspetor de objetos": "Object Inspector",
    "Propriedades": "Properties",
    "Mensagens": "Messages",
    "Ferramentas": "Tools",
    "Entidades": "Entities",
    "Relacionamentos": "Relationships",
    "Generalizações": "Generalizations",
    "Atributos sem dono": "Attributes without owner",
    "Outros": "Others",
    "Conexões": "Connections",
    "Nome de um elemento ou texto": "Name of an element or text",
    "Nome": "Name",
    "Tipo": "Kind",
    "Nada encontrado": "Nothing found",
    "{n} encontrado(s)": "{n} found",
    "(sem nome)": "(no name)",
    "Erro": "Error",
    "Aviso": "Warning",
    "Elemento": "Element",
    "Mensagem": "Message",
    "Nenhum problema no modelo.": "No problems in the model.",
    "{erros} erro(s), {avisos} aviso(s)": "{erros} error(s), {avisos} warning(s)",
    "Tipo:": "Kind:",
    "Nome:": "Name:",
    "Tipo SQL:": "SQL type:",
    "Pode ser nulo": "Nullable",
    "Conexão:": "Connection:",
    "Liga:": "Links:",
    "Rótulo:": "Label:",
    "Nada selecionado.": "Nothing selected.",
    "{n} figuras selecionadas.": "{n} figures selected.",
    "Atributo derivado não tem tipo.": "A derived attribute has no type.",
    # --- verificação e recomendação ---------------------------------------------------------
    "as duas pontas estão soltas": "both ends are loose",
    "a ponta de início está solta": "the start end is loose",
    "a ponta de fim está solta": "the end is loose",
    "ponta solta": "loose end",
    "{conexao} não é aceita entre {inicio} e {fim}": "{conexao} is not accepted between"
    " {inicio} and {fim}",
    "entidade sem atributo chave": "entity without a key attribute",
    "entidade fraca sem relacionamento identificador": "weak entity without an identifying"
    " relationship",
    "relacionamento identificador sem entidade fraca": "identifying relationship without a weak"
    " entity",
    "relacionamento com menos de dois participantes (no recursivo, ligue a entidade duas vezes)": (
        "relationship with fewer than two participants (for a recursive one, link the entity twice)"
    ),
    "especialização sem superclasse ou sem subclasse": "specialization without a superclass or"
    " without a subclass",
    "atributo sem ligação de atributo com um dono": "attribute without an attribute link to an"
    " owner",
    "Aviso: {aviso}": "Warning: {aviso}",
    "aviso de estrutura": "structure warning",
    "avisos de estrutura": "structure warnings",
    "erro de conexão": "connection error",
    "erros de conexão": "connection errors",
    " e ": " and ",
    "{primeiros} e {ultimo}": "{primeiros} and {ultimo}",
    "{partes} (veja o painel Mensagens)": "{partes} (see the Messages panel)",
    "Liga: {pares}": "Links: {pares}",
    "Conexões aceitas entre {a} e {b}: {nomes}": "Connections accepted between {a} and {b}:"
    " {nomes}",
    "Nenhuma conexão aceita entre {a} e {b}": "No connection accepted between {a} and {b}",
    "Esta conexão não é aceita entre estes elementos (será marcada).": "This connection is not"
    " accepted between these elements (it will be marked).",
    # --- desfazer e refazer (nomes dos passos) ----------------------------------------------
    "Adicionar elemento": "Add element",
    "Criar": "Create",
    "Conectar": "Connect",
    "Excluir": "Delete",
    "Mover": "Move",
    "Alinhar": "Align",
    "Redimensionar": "Resize",
    "Renomear": "Rename",
    "Trazer para a frente": "Bring to front",
    "Enviar para trás": "Send to back",
    "Mudar tipo": "Change Type",
    "Mudar anulabilidade": "Change nullability",
    "Mudar rótulo": "Change label",
    "Mudar tipo de conexão": "Change connection type",
    "Adicionar vértice": "Add vertex",
    "Mover vértice": "Move vertex",
    "Remover vértice": "Remove vertex",
    "Endireitar linha": "Straighten line",
    "Reconectar": "Reconnect",
    "Corrigir tipos de atributo": "Fix attribute types",
    "Agrupar": "Group",
    "Desagrupar": "Ungroup",
    "Colar": "Paste",
    "Duplicar": "Duplicate",
    # --- arquivos ----------------------------------------------------------------------------
    "Sem título": "Untitled",
    "Abrir modelo": "Open model",
    "Salvar modelo": "Save model",
    "Modelos do TerraER (*.xml)": "TerraER models (*.xml)",
    "Modelos do TerraER (*.xml);;Todos os arquivos (*)": "TerraER models (*.xml);;All files (*)",
    "Salvar as alterações em {nome}?": "Save the changes to {nome}?",
    "Salvo em {caminho}": "Saved to {caminho}",
    "Não foi possível abrir o arquivo": "Could Not Open the File",
    "Não foi possível salvar o arquivo": "Could Not Save the File",
    "Sem permissão para gravar neste local.": "No permission to write to this location.",
    "Já existe uma pasta com esse nome.": "A folder with this name already exists.",
    "A pasta de destino não existe.": "The destination folder does not exist.",
    "Não há espaço livre no disco.": "There is no free space on the disk.",
    "O disco é somente leitura.": "The disk is read-only.",
    "Ocorreu um erro ao gravar o arquivo.": "An error occurred while writing the file.",
    "{motivo}\n\nDetalhe: {detalhe}": "{motivo}\n\nDetail: {detalhe}",
    "Tipos de atributo inválidos": "Invalid Attribute Types",
    "Estes atributos tinham um tipo que o TerraER não reconhece e passaram a usar o tipo padrão."
    " O TerraER abriria o arquivo, mas não conseguiria salvá-lo.": "These attributes had a type"
    " that TerraER does not recognize and now use the default type. TerraER would open the"
    " file, but could not save it.",
    "… e mais {n}": "… and {n} more",
    # Conexão livre (RF-25)
    "Conexões livres apagadas": "Free Connections Deleted",
    "O HaradaER não usa a conexão livre, que não tem significado no modelo ER."
    " Foi apagada 1 deste arquivo, entre:": (
        "HaradaER doesn't use the free connection, which has no meaning in the ER model."
        " 1 was deleted from this file, between:"
    ),
    "O HaradaER não usa a conexão livre, que não tem significado no modelo ER."
    " Foram apagadas {n} deste arquivo, entre:": (
        "HaradaER doesn't use the free connection, which has no meaning in the ER model."
        " {n} were deleted from this file, between:"
    ),
    "O arquivo em disco só muda quando você salvar.": (
        "The file on disk only changes when you save."
    ),
    # Texto (RF-26, RF-27)
    "Texto": "Text",
    "Textos": "Texts",
    "Criar texto": "Create text",
    "Editar texto": "Edit text",
    "Textos convertidos": "Texts Converted",
    "{link} ({tecla}+clique abre)": "{link} ({tecla}+click opens it)",
    "{tecla}+clique marca ou desmarca a tarefa": "{tecla}+click checks or unchecks the task",
    "Marcar tarefa": "Check task",
    "Só links da web (http, https) e de e-mail abrem: {link}": (
        "Only web (http, https) and e-mail links open: {link}"
    ),
    "texto": "text",
    "texto em negrito": "bold text",
    "papel": "role",
    "O HaradaER tem um só tipo de texto, o Texto (a Área de Texto do TerraER)."
    " 1 texto deste arquivo virou Texto, no mesmo lugar e com a mesma fonte:": (
        "HaradaER has a single kind of text, the Text (TerraER's Text Area)."
        " 1 text in this file became a Text, in the same place and with the same font:"
    ),
    "O HaradaER tem um só tipo de texto, o Texto (a Área de Texto do TerraER)."
    " {n} textos deste arquivo viraram Texto, no mesmo lugar e com a mesma fonte:": (
        "HaradaER has a single kind of text, the Text (TerraER's Text Area)."
        " {n} texts in this file became Texts, in the same place and with the same font:"
    ),
    # --- exportar e copiar -------------------------------------------------------------------
    "Exportar desenho": "Export Drawing",
    "Imagem PNG": "PNG image",
    "Imagem JPG": "JPG image",
    "Desenho vetorial SVG": "SVG vector drawing",
    "Documento PDF": "PDF document",
    "O desenho está vazio.": "The drawing is empty.",
    "Não foi possível exportar o desenho": "Could Not Export the Drawing",
    "Exportado para {caminho}": "Exported to {caminho}",
    "não foi possível gravar {caminho}": "could not write {caminho}",
    "formato não suportado: {formato}": "unsupported format: {formato}",
    "(sem extensão)": "(no extension)",
    "Desenho copiado como imagem.": "Drawing copied as an image.",
    "Nada para copiar.": "Nothing to copy.",
    "A área de transferência não tem um modelo.": "The clipboard does not hold a model.",
    # --- erros ao abrir um arquivo (RNF-14) -------------------------------------------------
    "{mensagem} (linha {linha})": "{mensagem} (line {linha})",
    "o elemento raiz deve ser <drawing>, mas é <{tag}>": "the root element must be <drawing>,"
    " but it is <{tag}>",
    "o desenho não tem o elemento <figures>": "the drawing has no <figures> element",
    "tag desconhecida <{tag}> dentro de <{pai}>: o TerraER também não abre arquivos com essa tag": (
        "unknown tag <{tag}> inside <{pai}>: TerraER does not open files with this tag either"
    ),
    "o arquivo está vazio ou foi cortado antes do fim": "the file is empty or was cut off"
    " before the end",
    "o arquivo foi cortado no meio de um elemento": "the file was cut off in the middle of an"
    " element",
    "uma tag foi aberta e fechada com nomes diferentes": "a tag was opened and closed with"
    " different names",
    "há conteúdo depois do fim do desenho": "there is content after the end of the drawing",
    "o arquivo usa uma entidade não definida": "the file uses an undefined entity",
    "o texto contém um caractere que o XML não aceita (por exemplo um caractere de controle)": (
        "the text contains a character that XML does not accept (for example a control character)"
    ),
    "o XML tem um erro de sintaxe": "the XML has a syntax error",
    "o XML tem um caractere ou símbolo inválido": "the XML has an invalid character or symbol",
    "o arquivo declara entidades no DOCTYPE, o que não é aceito por segurança": "the file"
    " declares entities in the DOCTYPE, which is not accepted for security reasons",
    "declaração de entidade não é aceita por segurança": "entity declarations are not accepted"
    " for security reasons",
    "o arquivo tem elementos aninhados demais (limite {limite})": "the file has too many nested"
    " elements (limit {limite})",
    "<{nome}> tem 'ref' junto com outros atributos": "<{nome}> has 'ref' together with other"
    " attributes",
    '<{nome}> aponta para o id "{ref}", que não existe (ou aparece só depois)': "<{nome}> points"
    ' to the id "{ref}", which does not exist (or only appears later)',
    "o elemento raiz não pode ser uma referência": "the root element cannot be a reference",
    'o id "{id}" aparece em mais de um elemento (<{nome}>)': 'the id "{id}" appears in more'
    " than one element (<{nome}>)",
    "<{nome}> mistura texto e elementos, o que o formato não permite": "<{nome}> mixes text and"
    " elements, which the format does not allow",
    "o arquivo é grande demais (limite {limite} MiB)": "the file is too large (limit {limite} MiB)",
    "XML inválido: {motivo}": "Invalid XML: {motivo}",
    "o arquivo não tem nenhum elemento": "the file has no elements",
    # Ajuda (RF-21)
    "Aj&uda": "&Help",
    "&Relatar um problema…": "&Report a Problem…",
    "&Sugerir uma melhoria…": "&Suggest an Improvement…",
    "Abrir no navegador": "Open in Browser",
    "Não foi possível abrir o navegador. Copie este endereço:": (
        "The browser couldn't be opened. Copy this address:"
    ),
    # Atualizações (RF-22)
    "Verificar &atualizações": "Check for &Updates",
    "Verificar ao a&brir": "Check when &opening",
    "Versão nova": "New Version",
    "O HaradaER {nova} está disponível (você tem a {atual}).": (
        "HaradaER {nova} is available (you have {atual})."
    ),
    "&Baixar": "&Download",
    "Agora &não": "&Not Now",
    "Atualizações": "Updates",
    "Você já tem a versão mais recente ({atual}).": (
        "You already have the latest version ({atual})."
    ),
    "Não foi possível verificar agora (sem internet ou o GitHub não respondeu).": (
        "Couldn't check right now (no internet, or GitHub didn't respond)."
    ),
    "Atualizar e &reiniciar": "Update and &Restart",
    "Baixando o HaradaER {versao}…": "Downloading HaradaER {versao}…",
    "Conferindo a versão nova…": "Checking the new version…",
    "O HaradaER {versao} está pronto.": "HaradaER {versao} is ready.",
    "Se continuar agora, a atualização é instalada quando você fechar o HaradaER.": (
        "If you keep working now, the update is installed when you close HaradaER."
    ),
    "&Reiniciar agora": "&Restart Now",
    "Ao &fechar": "When I &Close",
    "HaradaER atualizado para a {versao}.": "HaradaER updated to {versao}.",
    "Atualização cancelada.": "Update canceled.",
    "Cancelar": "Cancel",
    "A atualização automática só funciona no programa baixado em Releases.": (
        "Automatic updates only work in the program downloaded from Releases."
    ),
    "Não há pacote do HaradaER para este processador.": (
        "There is no HaradaER package for this processor."
    ),
    "Não há pacote do HaradaER para este processador ({maquina}).": (
        "There is no HaradaER package for this processor ({maquina})."
    ),
    "Mova o HaradaER para a pasta Aplicativos e abra de lá para poder atualizar.": (
        "Move HaradaER to the Applications folder and open it from there to update."
    ),
    "Sem permissão para gravar na pasta {pasta}.": "No permission to write to the folder {pasta}.",
    "A versão {versao} ainda não está completa no GitHub. Tente mais tarde.": (
        "Version {versao} isn't complete on GitHub yet. Try again later."
    ),
    "O download veio corrompido. Tente de novo.": "The download was corrupted. Try again.",
    "O pacote baixado não pôde ser aberto.": "The downloaded package couldn't be opened.",
    "O pacote baixado tem um caminho inválido.": "The downloaded package has an invalid path.",
    "O pacote baixado não tem o programa.": "The downloaded package doesn't contain the program.",
    "A versão nova não abriu neste computador.": "The new version didn't open on this computer.",
    "Não foi possível baixar a versão nova ({erro}).": (
        "Couldn't download the new version ({erro})."
    ),
    "Não foi possível trocar o programa ({erro}).": "Couldn't replace the program ({erro}).",
    "Não foi possível verificar agora ({erro}).": "Couldn't check right now ({erro}).",
    # Edição rápida
    "Edição rápid&a": "Quick Edit&ing",
    "Atalhos de uma tecla para as ferramentas ({teclas})": "One-key shortcuts for the tools"
    " ({teclas})",
    "Espaço cria um elemento: escolha antes um elemento.": (
        "Space creates an element: choose an element first."
    ),
    "Ponha o mouse sobre o desenho.": "Put the mouse over the drawing.",
    "{conexao} não liga {a} e {b}.": "{conexao} doesn't connect {a} and {b}.",
    # Atalhos do teclado
    "Atalhos do &teclado": "&Keyboard Shortcuts",
    "Atalhos do teclado": "Keyboard Shortcuts",
    "Buscar atalho": "Search shortcuts",
    "Edição rápida (Ctrl+Shift+E)": "Quick editing (Ctrl+Shift+E)",
    "Ação": "Action",
    "Trocar o tipo do elemento selecionado (com Selecionar)": (
        "Change the selected element's type (with Select)"
    ),
    "Letra da família": "Family letter",
    "Atalho": "Shortcut",
    "Mouse e gestos": "Mouse and gestures",
    "Voltar uma posição no ciclo": "Go back one step in the cycle",
    "Shift + letra": "Shift + letter",
    "Criar onde está o mouse": "Create where the mouse is",
    "Espaço": "Space",
    "Voltar para Selecionar": "Back to Select",
    "Zoom": "Zoom",
    "Pinça, ou Ctrl + roda do mouse": "Pinch, or Ctrl + mouse wheel",
    "Rolar o desenho": "Scroll the drawing",
    "Dois dedos, ou a roda do mouse": "Two fingers, or the mouse wheel",
    "Mover a seleção": "Move the selection",
    "Setas, ou Shift + setas para 10": "Arrow keys, or Shift + arrows for 10",
    "Mover o desenho": "Pan the drawing",
    "Botão do meio e arrastar": "Middle button and drag",
    "Manter a ferramenta depois de criar": "Keep the tool after creating",
    "Shift + clique": "Shift + click",
    "Editar o nome": "Edit the name",
    "Duplo clique no elemento": "Double-click the element",
    "Novo vértice na conexão": "New bend on the connection",
    "Duplo clique na linha": "Double-click the line",
    "Tirar um vértice": "Remove a bend",
    "Duplo clique no vértice": "Double-click the bend",
    # Trocar tipo
    "Trocar tipo": "Change Type",
    "Trocar &tipo": "Change &Type",
    "Ao virar {tipo}, o elemento perde {perdas}. Trocar mesmo assim?": (
        "As {tipo}, the element loses {perdas}. Change anyway?"
    ),
    "a instrução SQL do atributo derivado": "the derived attribute's SQL statement",
    "o tipo SQL e a anulabilidade do atributo": "the attribute's SQL type and nullability",
    # Preferências e barra de comandos
    "&Preferências…": "Preference&s…",
    "Preferências": "Preferences",
    "Verificar &agora": "Check &Now",
    "Você tem a {atual}.": "You have {atual}.",
    "No máximo uma vez por dia, no GitHub.": "At most once a day, on GitHub.",
    # Sobre, tela cheia e menu Janela (macOS)
    "S&obre o HaradaER": "&About HaradaER",
    "Sobre o HaradaER": "About HaradaER",
    "Ferramenta de modelagem Entidade-Relacionamento compatível com o TerraER 3.14.": (
        "Entity-Relationship modeling tool compatible with TerraER 3.14."
    ),
    "Software livre, sob a licença GNU GPL versão 3.": (
        "Free software, under the GNU GPL version 3 license."
    ),
    "Tela c&heia": "Full &Screen",
    # Zoom digitado, contagem de erros e Restaurar padrões
    "Digite a porcentagem e tecle Enter": "Type the percentage and press Enter",
    "erro": "error",
    "erros": "errors",
    "aviso": "warning",
    "avisos": "warnings",
    "Verificação desligada": "Checking off",
    "Restaurar": "Restore",
    "&Configurações": "&Settings",
    "&Tema": "T&heme",
    "Mostrar &faixa de ferramentas": "Show &Tool Strip",
    "Mostrar &barra de status": "Show Status &Bar",
    "&Restaurar todos os padrões": "&Restore All Defaults",
    "A verificação está desligada (Configurações › Verificar modelo).": (
        "Checking is off (Settings › Check model)."
    ),
    "Trocar o &idioma…": "Switch Application &Language…",
    "&Manual do HaradaER": "HaradaER &Handbook",
    "Manual do HaradaER": "HaradaER Handbook",
    "Buscar no manual": "Search the handbook",
    "&Anterior": "&Previous",
    "Pró&ximo": "&Next",
    "{atual} de {total}": "{atual} of {total}",
    "D&esmarcar tudo": "Dese&lect All",
    # Cópia de recuperação (Preferências e pergunta ao abrir)
    "Cópia de recuperação": "Recovery copy",
    "Gravar a &cada:": "Save &every:",
    "Desligada": "Off",
    "min": "min",
    "Guarda as alterações não salvas fora do arquivo. Se o HaradaER fechar"
    " de repente, elas são oferecidas na próxima vez que ele abrir.": (
        "Keeps unsaved changes outside the file. If HaradaER closes unexpectedly, they are"
        " offered the next time it opens."
    ),
    "Voltar ao padrão o tema, as barras, a grade, os painéis, a verificação, a"
    " Edição rápida, as atualizações e a cópia de recuperação? O idioma e os arquivos"
    " recentes não mudam.": (
        "Reset the theme, bars, grid, panels, checking, Quick editing, updates and recovery"
        " copy to the defaults? The language and recent files don't change."
    ),
    "Recuperar alterações": "Recover Changes",
    "O HaradaER fechou sem salvar estes modelos. Recuperar as alterações?": (
        "HaradaER closed without saving these models. Recover the changes?"
    ),
    "Os modelos abrem como não salvos; os arquivos originais só mudam quando você salvar.": (
        "The models open as unsaved; the original files only change when you save."
    ),
    "Recuperar": "Recover",
    "Descartar": "Discard",
    "Decidir depois": "Decide Later",
    "nunca salvo": "never saved",
    "Não foi possível recuperar o modelo": "Could Not Recover the Model",
    "Não foi possível gravar a cópia de recuperação: {erro}": (
        "Could not save the recovery copy: {erro}"
    ),
    "Fechar o painel {painel}": "Close the {painel} panel",
    "Soltar o painel {painel}": "Float the {painel} panel",
    "Localizar no modelo": "Find in the model",
    "Rolar para a direita": "Scroll right",
    "Rolar para a esquerda": "Scroll left",
    "Tro&car tipo": "Change T&ype",
    "Adicionar &vértice": "Add &Vertex",
    "E&ndireitar linha": "&Straighten Line",
    "&Fechar aviso": "&Close Notice",
    "Achado anterior": "Previous match",
    "Próximo achado": "Next match",
    "Conexão": "Connection",
    "Liga": "Connects",
    "Rótulo": "Label",
    "Tipo SQL": "SQL type",
    "Elementos do modelo": "Model elements",
    "Erros e avisos do modelo": "Model errors and warnings",
    "Faixa de ferramentas": "Tool strip",
    (
        "O arquivo não existe mais nesse lugar: pode ter sido movido, renomeado ou apagado. "
        "Procure-o de novo em Arquivo › Abrir…."
    ): (
        "The file is no longer there: it may have been moved, renamed or deleted. Look for it "
        "again in File › Open…."
    ),
    (
        "O arquivo não é um modelo que o HaradaER consiga ler: o conteúdo não segue o formato do "
        "TerraER. Confira se é o arquivo certo, ou abra-o no TerraER para ver se ele também "
        "recusa."
    ): (
        "The file is not a model HaradaER can read: its content does not follow the TerraER "
        "format. Check that it is the right file, or open it in TerraER to see whether it refuses "
        "it too."
    ),
    "O modelo está vazio. Escolha um elemento na faixa de ferramentas e clique no desenho.": (
        "The model is empty. Pick an element in the tool strip and click the drawing."
    ),
    "O nome escolhido é de uma pasta, e não de um arquivo.": (
        "The chosen name is a folder, not a file."
    ),
    "Ocorreu um erro ao ler o arquivo. Tente de novo em instantes.": (
        "An error occurred while reading the file. Try again in a moment."
    ),
    "Sem permissão para ler este arquivo. Copie-o para uma pasta sua e abra a cópia.": (
        "No permission to read this file. Copy it to one of your folders and open the copy."
    ),
    "Abas dos painéis": "Panel tabs",
    "Atalhos": "Shortcuts",
    "Desenho do modelo": "Model drawing",
    "Intervalo da cópia de recuperação": "Recovery copy interval",
    "Texto do manual": "Manual text",
    # Diálogo de arquivo do Qt (ICO-04, IDI-02)
    "Abrir": "Open",
    "Salvar": "Save",
    "Procurar em:": "Look in:",
    "Nome do arquivo:": "File name:",
}
