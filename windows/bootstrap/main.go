// Windows source installer. No network access; requires existing Python 3.10+.
package main

import (
	"archive/zip"
	"bytes"
	"context"
	_ "embed"
	"errors"
	"fmt"
	"io"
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
func python() (string, []string, error) {
	for _, x := range []struct {
		p string
		a []string
	}{{"py", []string{"-3"}}, {"python", nil}} {
		p, e := exec.LookPath(x.p)
		if e != nil {
			continue
		}
		ctx, cancel := context.WithTimeout(context.Background(), 8*time.Second)
		args := append(append([]string{}, x.a...), "-c", "import sys,sqlite3,tkinter; assert sys.version_info >= (3,10)")
		cmd := exec.CommandContext(ctx, p, args...)
		cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
		e = cmd.Run()
		cancel()
		if e == nil {
			return p, x.a, nil
		}
	}
	return "", nil, errors.New("Instale Python 3.10 ou superior de python.org, com Tcl/Tk e o launcher py ou PATH, e tente novamente.")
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
		if filepath.IsAbs(n) || n == ".." || strings.HasPrefix(n, ".."+string(os.PathSeparator)) || f.Mode()&os.ModeSymlink != 0 {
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
func install(root string) error {
	if dialog("Instalar a Fábrica de Receitas 34.0.0 para este usuário?\nRequer Python 3.10+ com Tcl/Tk instalado. Nenhum dado do catálogo será apagado.", 0x24) != 6 {
		return nil
	}
	if _, _, e := python(); e != nil {
		return e
	}
	if e := os.MkdirAll(root, 0755); e != nil {
		return e
	}
	dst := filepath.Join(root, "app-34.0.0")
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
	if _, e = os.Stat(dst); e == nil {
		return launchInstalled(root)
	} else if !os.IsNotExist(e) {
		return e
	}
	if e = os.Rename(tmp, dst); e != nil {
		return e
	}
	target := filepath.Join(dst, "FabricaReceitas.exe")
	ps := `$ErrorActionPreference='Stop'; $w=New-Object -ComObject WScript.Shell; $p=Join-Path ([Environment]::GetFolderPath('Programs')) 'Fábrica de Receitas.lnk'; $s=$w.CreateShortcut($p); $s.TargetPath=$env:FABRICA_LAUNCH; $s.Arguments='--launch'; $s.WorkingDirectory=Split-Path $env:FABRICA_LAUNCH; $s.IconLocation=$env:FABRICA_LAUNCH+',0'; $s.Save()`
	cmd := exec.Command("powershell.exe", "-NoProfile", "-NonInteractive", "-Command", ps)
	cmd.Env = append(os.Environ(), "FABRICA_LAUNCH="+target)
	cmd.SysProcAttr = &syscall.SysProcAttr{HideWindow: true}
	if e = cmd.Run(); e != nil {
		dialog("Instalado. Não foi possível criar o atalho. Abra com --launch: "+target, 0x30)
	} else {
		dialog("Instalação concluída. A janela do programa será aberta agora.\nPara remover, exclua a pasta app-34.0.0 e o atalho; preserve a pasta dados.", 0x40)
	}
	return launchInstalled(root)
}
func launchInstalled(root string) error {
	target := filepath.Join(root, "app-34.0.0", "FabricaReceitas.exe")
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
	if e == nil {
		self, _ := os.Executable()
		_, installed := os.Stat(filepath.Join(filepath.Dir(self), "src", "desktop.py"))
		if (len(os.Args) > 1 && os.Args[1] == "--launch") || installed == nil {
			e = launch(root)
		} else {
			e = install(root)
		}
	}
	if e != nil {
		dialog(fmt.Sprint(e), 0x10)
		os.Exit(1)
	}
}
