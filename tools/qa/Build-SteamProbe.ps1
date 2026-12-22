param([Parameter(Mandatory)] [string]$Run,[string]$ReopenHash='',[switch]$Commands)
$ErrorActionPreference='Stop'
$root=(Resolve-Path $Run).Path
if ((Split-Path (Split-Path $root) -Leaf) -ne 'agent-runs' -or !(Test-Path "$root/RUN.json")) {throw 'Expected an owned agent run'}
if ($ReopenHash -and $ReopenHash -cnotmatch '^[0-9a-f]{64}$') {throw 'Invalid reopen hash'}
$src=Get-Content tools/PackData/CurseForge/Forge118SteamQaAgent.java -Raw
$src=$src.Replace('root.resolve("runtime-qa")','root.resolve("fixture")').Replace('"LanMcPackQa"','"SweetieQa"')
if ($Commands) {
    if ($ReopenHash) {throw 'Use a separate fresh commands-on world'}
    $src=$src.Replace('worldPrefix + suffix;', 'worldPrefix + "Commands" + suffix;')
    $src=$src.Replace('get(null), false, gameRules.getConstructor()', 'get(null), true, gameRules.getConstructor()')
    $src=$src.Replace('"commands", false', '"commands", true')
    $src=$src.Replace('.noneMatch(check -> !check.getKey().equals("savedSurvivalMode") && check.getValue())', '.allMatch(check -> check.getValue())')
    $src=$src.Replace('Native PlayerList granted command permission in a commands-off world.', 'Missing command access in a commands-on world.')
    if ($src -notmatch 'true, gameRules.getConstructor' -or $src -notmatch 'allMatch\(check -> check.getValue') {throw 'Review updated Steam QA before use'}
}
$bridge=@"
        Path fixture = Path.of(System.getProperty("lanminecraft.qa.root")).toRealPath();
        System.setProperty(PREFIX + "run", fixture.getParent().toString());
        System.setProperty(PREFIX + "game", System.getProperty("lanminecraft.qa.game"));
        System.setProperty(PREFIX + "evidence", System.getProperty("lanminecraft.qa.evidence"));
        System.setProperty(PREFIX + "minecraftVersion", "1.20.1");
        System.setProperty(PREFIX + "expectedWindowTitle", "Sweetie Pack");
        System.setProperty(PREFIX + "reopenLevelSha256", "$ReopenHash");
"@
$src=$src.Replace('Path root = path("run");', $bridge + "`n        Path root = path(`"run`");")
$out=Join-Path $root 'steam-probe'
New-Item -ItemType Directory -Force "$out/classes" | Out-Null
Set-Content "$out/Forge118SteamQaAgent.java" $src
Set-Content "$out/manifest.mf" "Manifest-Version: 1.0`nPremain-Class: lanminecraft.qa.Forge118SteamQaAgent`n"
& "$env:JAVA_HOME/bin/javac" --release 17 -d "$out/classes" "$out/Forge118SteamQaAgent.java"
if ($LASTEXITCODE) {throw 'QA compilation failed'}
& "$env:JAVA_HOME/bin/jar" cfm "$out/probe.jar" "$out/manifest.mf" -C "$out/classes" .
if ($LASTEXITCODE) {throw 'QA packaging failed'}
