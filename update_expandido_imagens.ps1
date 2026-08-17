$ErrorActionPreference = 'Stop'

$docPath = 'C:\batelada\reator_batelada\Resumo_Expandido_EAIC_Joao_Elias.docx'

Add-Type -AssemblyName System.IO.Compression.FileSystem
Add-Type -AssemblyName System.IO.Compression

function Esc([string]$s) { [Security.SecurityElement]::Escape($s) }

$replacements = @(
    @(
        'A ferramenta resultante apresenta um fluxo contínuo desde a entrada dos dados até a exportação da análise. Na barra lateral, o usuário seleciona o tipo de reator, a fonte dos dados e as unidades. Na área principal, visualiza os valores carregados antes de iniciar o processamento. Essa organização reduz a possibilidade de executar uma análise com dados incorretos e permite utilizar o sistema sem programação. A implementação dos modos batelada e CSTR em uma mesma interface também amplia sua aplicação em diferentes configurações experimentais.',
        'A ferramenta resultante apresenta um fluxo contínuo desde a entrada dos dados até a exportação da análise. Na barra lateral, o usuário seleciona o tipo de reator, a fonte dos dados e as unidades. [ESPAÇO PARA IMAGEM 1 - Tela inicial da aplicação com seleção de reator e fonte de dados] Na área principal, visualiza os valores carregados antes de iniciar o processamento. Essa organização reduz a possibilidade de executar uma análise com dados incorretos e permite utilizar o sistema sem programação. A implementação dos modos batelada e CSTR em uma mesma interface também amplia sua aplicação em diferentes configurações experimentais.'
    ),
    @(
        'Nos testes com dados sintéticos de primeira ordem em batelada, o modelo de primeira ordem alcançou R² de 0,9983, RMSE de 1,82 mg/L e AIC de 42,31. O modelo de Monod também produziu ajuste elevado, com R² de 0,9971 e RMSE de 2,15 mg/L, mas apresentou AIC de 45,08. O modelo de ordem zero obteve R² de 0,9235, RMSE de 8,53 mg/L e AIC de 68,51. Assim, o menor AIC correspondeu ao modelo empregado na geração do conjunto, demonstrando que a penalização da complexidade foi relevante para distinguir ajustes com valores de R² muito próximos.',
        'Nos testes com dados sintéticos de primeira ordem em batelada, o modelo de primeira ordem alcançou R² de 0,9983, RMSE de 1,82 mg/L e AIC de 42,31. O modelo de Monod também produziu ajuste elevado, com R² de 0,9971 e RMSE de 2,15 mg/L, mas apresentou AIC de 45,08. O modelo de ordem zero obteve R² de 0,9235, RMSE de 8,53 mg/L e AIC de 68,51. Assim, o menor AIC correspondeu ao modelo empregado na geração do conjunto, demonstrando que a penalização da complexidade foi relevante para distinguir ajustes com valores de R² muito próximos. [ESPAÇO PARA IMAGEM 2 - Gráfico comparando os três modelos ajustados e a curva experimental]'
    ),
    @(
        'Os resultados evidenciam que a avaliação conjunta das métricas é mais informativa que a observação isolada do coeficiente de determinação. Embora primeira ordem e Monod tenham reproduzido adequadamente os dados, o AIC favoreceu a descrição mais simples. A apresentação simultânea dos três ajustes permite ao pesquisador observar essas diferenças, analisar os parâmetros e evitar uma escolha baseada apenas na aparência das curvas. Para CSTR, os testes computacionais também indicaram capacidade de ajustar as formas derivadas do balanço de massa e identificar o comportamento cinético predominante.',
        'Os resultados evidenciam que a avaliação conjunta das métricas é mais informativa que a observação isolada do coeficiente de determinação. Embora primeira ordem e Monod tenham reproduzido adequadamente os dados, o AIC favoreceu a descrição mais simples. A apresentação simultânea dos três ajustes permite ao pesquisador observar essas diferenças, analisar os parâmetros e evitar uma escolha baseada apenas na aparência das curvas. [ESPAÇO PARA IMAGEM 3 - Tabela de métricas com R², RMSE, AIC e melhor modelo] Para CSTR, os testes computacionais também indicaram capacidade de ajustar as formas derivadas do balanço de massa e identificar o comportamento cinético predominante.'
    ),
    @(
        'A validação final deverá examinar resíduos, valores discrepantes, incerteza dos parâmetros e sensibilidade a diferentes níveis de ruído. Essas análises representam aprimoramentos de validação, não a reconstrução da ferramenta já desenvolvida.',
        'A validação final deverá examinar resíduos, valores discrepantes, incerteza dos parâmetros e sensibilidade a diferentes níveis de ruído. Essas análises representam aprimoramentos de validação, não a reconstrução da ferramenta já desenvolvida. [ESPAÇO PARA IMAGEM 4 - Tela de exportação ou relatório final gerado pela aplicação]'
    )
)

$archive = [IO.Compression.ZipFile]::Open($docPath, [IO.Compression.ZipArchiveMode]::Update)
try {
    $entry = $archive.GetEntry('word/document.xml')
    $reader = [IO.StreamReader]::new($entry.Open(), [Text.Encoding]::UTF8)
    try { $xml = $reader.ReadToEnd() } finally { $reader.Dispose() }

    foreach ($pair in $replacements) {
        $old = Esc $pair[0]
        $new = Esc $pair[1]
        if (-not $xml.Contains($old)) {
            throw "Trecho esperado nao encontrado: $($pair[0].Substring(0, [Math]::Min(80, $pair[0].Length)))"
        }
        $xml = $xml.Replace($old, $new)
    }

    $entry.Delete()
    $newEntry = $archive.CreateEntry('word/document.xml', [IO.Compression.CompressionLevel]::Optimal)
    $writer = [IO.StreamWriter]::new($newEntry.Open(), [Text.UTF8Encoding]::new($false))
    try { $writer.Write($xml) } finally { $writer.Dispose() }
}
finally {
    $archive.Dispose()
}

Write-Output $docPath
