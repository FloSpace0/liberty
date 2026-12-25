# Liberty

# Raspberry OS requirements
## Problem with libSDL2_mixer-2

if you found this ERROR:
```bash
```
```bash
(ImportError: libSDL2_mixer-2.0.so.0: cannot open shared object file: No such file or directory)
```
```
```


then  use this comand:
```bash
sudo apt update && sudo apt install -y libsdl2-mixer-2.0-0 libsdl2-image-2.0-0 libsdl2-ttf-2.0-0
```

that's because it is needed for pygame-ce
```
