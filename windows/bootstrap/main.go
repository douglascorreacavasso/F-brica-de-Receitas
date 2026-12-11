// Windows x64 installer: provisions verified CPython when absent.
package main

import (
	"archive/zip"
	"bytes"
	"context"
	"crypto/sha256"
	_ "embed"
	"encoding/hex"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"syscall"
	"time"
	"unsafe"
)

//go:embed payload.zip
var payload []byte
var user32 = syscall.NewLazyDLL("user32.dll")
var message = user32.NewProc("MessageBoxW")

func dialog(s string, flags uintptr) uintptr {
	a, _ := syscall.UTF16PtrFromString(s)
	b, _ := syscall.UTF16PtrFromString("Fábrica de Receitas")
	r, _, _ := message.Call(0, uintptr(unsafe.Pointer(a)), uintptr(unsafe.Pointer(b)), flags)
	return r
}

const version = "35.0.0"
const runtimeURL = "https://www.python.org/ftp/python/3.13.13/python-3.13.13-amd64.exe"
const runtimeHash = "3c9c81d80f91c002ced86d645422d81432c68c7d9b6b0e974768ca2e449a4d00"

func checkPython(p string, a []string) bool {
	ctx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, p, append(append([]string{}, a...), "-c", "import sys,sqlite3,tkinter,json; assert sys.version_info >= (3,10)")...)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	return cmd.Run() == nil
}
func python() (string, []string, error) {
	root, e := base()
	if e != nil {
		return "", nil, e
	}
	candidates := []struct {
		p string
		a []string
	}{{filepath.Join(root, "runtime", "python.exe"), nil}, {"py", []string{"-3"}}, {"python", nil}}
	for _, x := range candidates {
		p, e := exec.LookPath(x.p)
		if e == nil && !strings.Contains(strings.ToLower(p), `\windowsapps\`) && checkPython(p, x.a) {
			return p, x.a, nil
		}
	}
	return "", nil, errors.New("Python/Tk indisponível. Execute novamente o instalador para reparar.")
}
func provision(root string) error {
	if _, _, e := python(); e == nil {
		return nil
	}
	tmp, e := os.CreateTemp(root, "python-*.exe")
	if e != nil {
		return e
	}
	defer os.Remove(tmp.Name())
	defer tmp.Close()
	client := http.Client{Timeout: 10 * time.Minute, CheckRedirect: func(r *http.Request, via []*http.Request) error {
		if len(via) > 3 || r.URL.Scheme != "https" || r.URL.Hostname() != "www.python.org" {
			return errors.New("Redirecionamento não autorizado")
		}
		return nil
	}}
	resp, e := client.Get(runtimeURL)
	if e != nil {
		return fmt.Errorf("Download Python: %w", e)
	}
	defer resp.Body.Close()
	if resp.StatusCode != 200 {
		return fmt.Errorf("Download Python: HTTP %d", resp.StatusCode)
	}
	h := sha256.New()
	n, e := io.Copy(io.MultiWriter(tmp, h), io.LimitReader(resp.Body, 50<<20))
	if e != nil {
		return e
	}
	if e = tmp.Close(); e != nil {
		return e
	}
	if n >= 50<<20 || hex.EncodeToString(h.Sum(nil)) != runtimeHash {
		return errors.New("SHA-256 do Python divergente; instalação cancelada")
	}
	cmd := exec.Command(tmp.Name(), "/passive", "InstallAllUsers=0", "TargetDir="+filepath.Join(root, "runtime"), "Include_tcltk=1", "Include_launcher=0", "Include_test=0", "Include_pip=0", "PrependPath=0", "AssociateFiles=0", "Shortcuts=0")
	if e = cmd.Run(); e != nil {
		return fmt.Errorf("Instalação do Python falhou: %w", e)
	}
	_, _, e = python()
	return e
}
func selfTest(dir string) error {
	p, a, e := python()
	if e != nil {
		return e
	}
	f, e := os.CreateTemp("", "fabrica-test-*.json")
	if e != nil {
		return e
	}
	f.Close()
	defer os.Remove(f.Name())
	os.Remove(f.Name())
	ctx, cancel := context.WithTimeout(context.Background(), 60*time.Second)
	defer cancel()
	cmd := exec.CommandContext(ctx, p, append(append([]string{}, a...), filepath.Join(dir, "src", "desktop.py"), "--self-test", f.Name())...)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	out, e := cmd.CombinedOutput()
	if e != nil {
		return fmt.Errorf("Autoteste: %v %s", e, out)
	}
	data, e := os.ReadFile(f.Name())
	if e != nil {
		return e
	}
	var results map[string]bool
	if e = json.Unmarshal(data, &results); e != nil {
		return e
	}
	for _, key := range strings.Fields("sintetizar planejar refinar descobrir acoes condicionais conformidade decompor parametricas guardas_compostas grafo replanejar") {
		if !results[key] {
			return fmt.Errorf("Motor não aprovado: %s", key)
		}
	}
	if len(results) != 12 {
		return errors.New("Resultado do autoteste incompleto ou inesperado")
	}
	return nil
}
func base() (string, error) {
	p := os.Getenv("LOCALAPPDATA")
	if p == "" {
		return "", errors.New("LOCALAPPDATA indisponível")
	}
	return filepath.Join(p, "FabricaDeReceitas"), nil
}
func extract(dir string) error {
	z, e := zip.NewReader(bytes.NewReader(payload), int64(len(payload)))
	if e != nil {
		return e
	}
	for _, f := range z.File {
		n := filepath.Clean(filepath.FromSlash(f.Name))
		if filepath.IsAbs(n) || filepath.VolumeName(n) != "" || n == ".." || strings.HasPrefix(n, ".."+string(os.PathSeparator)) || f.Mode()&os.ModeSymlink != 0 {
			return errors.New("Entrada ZIP inválida")
		}
		p := filepath.Join(dir, n)
		if f.FileInfo().IsDir() {
			if e = os.MkdirAll(p, 0755); e != nil {
				return e
			}
			continue
		}
		if e = os.MkdirAll(filepath.Dir(p), 0755); e != nil {
			return e
		}
		r, e := f.Open()
		if e != nil {
			return e
		}
		w, e := os.Create(p)
		if e != nil {
			r.Close()
			return e
		}
		_, e = io.Copy(w, r)
		ce := w.Close()
		r.Close()
		if e != nil {
			return e
		}
		if ce != nil {
			return ce
		}
	}
	return nil
}
func install(root string, silent bool) error {
	if !silent && dialog("Instalar a Fábrica de Receitas 35.0.0?\nSe necessário, Python e Tcl/Tk serão baixados do site oficial, com verificação SHA-256. Nenhum dado do catálogo será apagado.", 0x24) != 6 {
		return nil
	}
	if e := os.MkdirAll(root, 0755); e != nil {
		return e
	}
	if e := provision(root); e != nil {
		return e
	}
	dst := filepath.Join(root, "app-35.0.0")
	tmp, e := os.MkdirTemp(root, "instalacao-")
	if e != nil {
		return e
	}
	defer os.RemoveAll(tmp)
	if e = extract(tmp); e != nil {
		return e
	}
	self, e := os.Executable()
	if e != nil {
		return e
	}
	b, e := os.ReadFile(self)
	if e != nil {
		return e
	}
	if e = os.WriteFile(filepath.Join(tmp, "FabricaReceitas.exe"), b, 0755); e != nil {
		return e
	}
	if e = selfTest(tmp); e != nil {
		return e
	}
	backup := dst + ".backup"
	if _, e = os.Stat(backup); e == nil {
		return errors.New("Backup de instalação existente; revise antes de reinstalar")
	}
	had := false
	if _, e = os.Stat(dst); e == nil {
		if e = os.Rename(dst, backup); e != nil {
			return e
		}
		had = true
	} else if !os.IsNotExist(e) {
		return e
	}
	if e = os.Rename(tmp, dst); e != nil {
		if had {
			os.Rename(backup, dst)
		}
		return e
	}
	if had {
		os.RemoveAll(backup)
	}
	target := filepath.Join(dst, "FabricaReceitas.exe")
	ps := `$ErrorActionPreference='Stop'; $w=New-Object -ComObject WScript.Shell; $p=Join-Path ([Environment]::GetFolderPath('Programs')) 'Fábrica de Receitas.lnk'; $s=$w.CreateShortcut($p); $s.TargetPath=$env:FABRICA_LAUNCH; $s.Arguments='--launch'; $s.WorkingDirectory=Split-Path $env:FABRICA_LAUNCH; $s.IconLocation=$env:FABRICA_LAUNCH+',0'; $s.Save()`
	cmd := exec.Command("powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps)
	cmd.Env = append(os.Environ(), "FABRICA_LAUNCH="+target)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	if e = cmd.Run(); e != nil {
		if !silent {
			dialog("Instalado. Não foi possível criar o atalho. Abra: "+target, 0x30)
		} else {
			return e
		}
	} else if !silent {
		dialog("Instalação concluída. A janela do programa será aberta agora.\nPara remover, exclua a pasta app-35.0.0 e o atalho; preserve a pasta dados.", 0x40)
	}
	if silent {
		return nil
	}
	return launchInstalled(root)
}
func launchInstalled(root string) error {
	target := filepath.Join(root, "app-35.0.0", "FabricaReceitas.exe")
	cmd := exec.Command(target, "--launch")
	return cmd.Start()
}
func launch(root string) error {
	p, a, e := python()
	if e != nil {
		return e
	}
	self, e := os.Executable()
	if e != nil {
		return e
	}
	src := filepath.Join(filepath.Dir(self), "src", "desktop.py")
	if _, e = os.Stat(src); e != nil {
		return e
	}
	args := append(a, src)
	if len(a) == 0 {
		w := filepath.Join(filepath.Dir(p), "pythonw.exe")
		if _, err := os.Stat(w); err == nil {
			p = w
		}
	}
	cmd := exec.Command(p, args...)
	cmd.Env = append(os.Environ(), "FABRICA_DADOS="+filepath.Join(root, "dados"))
	cmd.Dir = filepath.Dir(src)
	cmd.SysProcAttr = &syscall.SysProcAttr{CreationFlags: 0x08000000, HideWindow: true}
	out, e := cmd.CombinedOutput()
	if e != nil {
		return fmt.Errorf("Falha ao iniciar a janela: %v\n%s", e, string(out))
	}
	return nil
}
func main() {
	root, e := base()
	arg := ""
	if len(os.Args) > 1 {
		arg = os.Args[1]
	}
	silent := arg == "--install-silent" || arg == "--verify"
	if e == nil {
		switch arg {
		case "--verify":
			e = selfTest(filepath.Join(root, "app-35.0.0"))
		case "--launch":
			e = launch(root)
		case "--install-silent":
			e = install(root, true)
		case "":
			self, _ := os.Executable()
			if strings.EqualFold(filepath.Base(self), "FabricaReceitas.exe") && strings.EqualFold(filepath.Dir(self), filepath.Join(root, "app-35.0.0")) {
				e = launch(root)
			} else {
				e = install(root, false)
			}
		default:
			e = errors.New("Opção desconhecida")
		}
	}
	if e != nil {
		if silent {
			fmt.Fprintln(os.Stderr, e)
		} else {
			dialog(fmt.Sprint(e), 0x10)
		}
		os.Exit(1)
	}
}
