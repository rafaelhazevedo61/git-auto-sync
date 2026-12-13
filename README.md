# Git Auto Sync

Aplicativo desktop para Windows que organiza repositórios Git locais e, nas próximas versões, fará atualização automática com verificações de segurança.

> **Versão 0.0.1 (fundação):** cadastro, remoção e inspeção local. **Ainda não faz pull automático.**

## Requisitos

- Windows 10/11 (interface também pode ser executada em Linux com ambiente gráfico)
- Python 3.12 ou superior
- Git instalado e disponível no PATH

## Instalação

```powershell
git clone https://github.com/rafaelhazevedo61/git-auto-sync.git
cd git-auto-sync
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[test]"
python -m git_auto_sync.main
```

Se a ativação do ambiente virtual estiver bloqueada, execute `.venv\Scripts\python.exe -m pip install -e ".[test]"` e, depois, `.venv\Scripts\python.exe -m git_auto_sync.main`.

## Testes

```powershell
python -m pytest -q
```

## Funcionalidades iniciais

- Dashboard escuro em português.
- Cadastro de diretório local e branch-alvo.
- Lista e remoção de cadastros (não apaga arquivos do repositório).
- Detecção de Git e verificação somente de leitura da branch local e alterações pendentes.
- Configurações armazenadas no SQLite em `%LOCALAPPDATA%\GitAutoSync\git-auto-sync.db` (fora da pasta dos repositórios).
- Nenhuma credencial é armazenada.

Para desenvolver o auto-pull seguro, veja [ROADMAP](docs/ROADMAP.md) e [ARCHITECTURE](docs/ARCHITECTURE.md).

## Licença

Consulte o arquivo LICENSE do repositório, caso exista. Uma licença pública pode ser adicionada em PR separado.
