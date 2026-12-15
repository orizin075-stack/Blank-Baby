"""(r101) The mixin classes of the mods that name a given class (a quick look over the class files' bytes, no decompiling):
each line "jar<TAB>class". Usage: mixin_targets.py MODS_DIR internal/Name [more ...]"""
import os
import sys
import zipfile

MIXIN = b'Lorg/spongepowered/asm/mixin/Mixin;'


def main(mods, names):
    want = [n.encode() for n in names]
    for jar in sorted(os.listdir(mods)):
        if not jar.endswith('.jar'):
            continue
        try:
            z = zipfile.ZipFile(os.path.join(mods, jar))
        except (OSError, zipfile.BadZipFile):
            continue
        for n in z.namelist():
            if not n.endswith('.class') or 'ixin' not in n:
                continue
            try:
                b = z.read(n)
            except (OSError, zipfile.BadZipFile, RuntimeError):
                continue
            if MIXIN in b and any(w in b for w in want):
                print('%s\t%s' % (jar, n[:-6]))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:])
