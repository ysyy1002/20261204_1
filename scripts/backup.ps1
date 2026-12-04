# ===== PostgreSQL 자동 백업 스크립트 =====
# 사용법: powershell -File scripts\backup.ps1   (하루 1번 작업 스케줄러가 실행)

$ErrorActionPreference = "Stop"                                   # 오류가 나면 바로 멈춘다 (실패한 채 다음 단계로 넘어가지 않게)

# ---------- 설정 ----------
$ProjectDir = Split-Path -Parent $PSScriptRoot                    # 이 스크립트의 상위 폴더 = 프로젝트 폴더
$BackupDir  = Join-Path $ProjectDir "backup"                      # 백업 파일을 저장할 backup 폴더
$Keep       = 5                                                   # 남겨둘 백업 파일 개수
$PgBin      = "C:\Program Files\PostgreSQL\18\bin"                # pg_dump.exe 가 있는 폴더

# ---------- .env 에서 접속 정보 읽기 ----------
$line = Get-Content (Join-Path $ProjectDir ".env") -Encoding UTF8 |
        Where-Object { $_ -match '^DATABASE_URL=' } |
        Select-Object -First 1                                    # .env 에서 DATABASE_URL 줄만 찾는다

if ($line -notmatch '^DATABASE_URL=[^:]+://([^:]+):(.*)@([^:/@]+):(\d+)/(\w+)') {
    throw ".env 의 DATABASE_URL 형식을 읽을 수 없습니다."           # 형식이 다르면 이유를 알려주고 종료
}
$DbUser = $Matches[1]                                             # 사용자 이름
$DbPass = [uri]::UnescapeDataString($Matches[2])                  # 비밀번호 (%40 같은 인코딩을 원래 글자로 되돌림)
$DbHost = $Matches[3]                                             # 서버 주소
$DbPort = $Matches[4]                                             # 포트 번호
$DbName = $Matches[5]                                             # 데이터베이스 이름

# ---------- 백업 파일 만들기 ----------
New-Item -ItemType Directory -Force -Path $BackupDir | Out-Null   # backup 폴더가 없으면 만든다
$Stamp = Get-Date -Format "yyyyMMdd_HHmmss"                       # 현재 날짜와 시간 (예: 20261204_132315)
$File  = Join-Path $BackupDir "${DbName}_${Stamp}.dump"           # 파일 이름: DB이름_날짜_시간.dump

$env:PGPASSWORD = $DbPass                                         # 비밀번호를 pg_dump 에 넘긴다 (화면에는 출력 안 됨)
try {
    & "$PgBin\pg_dump.exe" -U $DbUser -h $DbHost -p $DbPort -Fc $DbName -f $File   # DB 전체를 압축 형식(-Fc)으로 백업
    if ($LASTEXITCODE -ne 0) { throw "pg_dump 실패 (종료 코드 $LASTEXITCODE)" }     # 백업이 실패했는지 확인
}
catch {
    Remove-Item $File -ErrorAction SilentlyContinue               # 실패하면 덜 만들어진 파일은 지운다
    throw                                                         # 오류를 그대로 알리고 종료 (오래된 백업은 건드리지 않음)
}
finally {
    Remove-Item Env:\PGPASSWORD -ErrorAction SilentlyContinue     # 비밀번호를 환경변수에서 즉시 지운다
}
Write-Host "백업 완료: $File"                                      # 만들어진 파일 경로 출력

# ---------- 오래된 백업 지우기 ----------
Get-ChildItem $BackupDir -Filter "${DbName}_*.dump" |             # 이 DB 의 백업 파일만 골라서
    Sort-Object Name -Descending |                                # 이름(날짜_시간) 기준으로 최신 것부터 정렬하고
    Select-Object -Skip $Keep |                                   # 최신 5개는 건너뛰고 나머지(오래된 것)만 선택해서
    ForEach-Object {
        Remove-Item $_.FullName                                   # 삭제한다
        Write-Host "오래된 백업 삭제: $($_.Name)"                  # 무엇을 지웠는지 출력
    }
