#!/usr/bin/env python3
"""Bring the app's current way of playing sounds into the homepage.

Usage: python3 tools/port_sound_engine.py <app UniwaPage.swift> <site index.html>
Takes from the app's Field page (pageDayD, the dotted one): the mixing chain at the end
(gentler squeeze, a ceiling so nothing clips), the per-sound output, and how one sound is
played (short hits lifted so they land). Everything else on the homepage stays as it is.
"""
import re, sys

def grab(s, name):
    i = s.find(name)
    if i < 0:
        raise SystemExit('not found: ' + name)
    j = s.find('{', i); d = 0
    for k in range(j, len(s)):
        if s[k] == '{': d += 1
        elif s[k] == '}':
            d -= 1
            if d == 0: return i, k + 1
    raise SystemExit('unbalanced: ' + name)

def take(src, dst, name):
    a, b = grab(src, name); c, e = grab(dst, name)
    return dst[:c] + src[a:b] + dst[e:]

swift, site = sys.argv[1], sys.argv[2]
pages = dict(re.findall(r'let (page\w+) = ##"""\n(.*?)\n"""##', open(swift).read(), re.S))
app = pages['pageDayD']
s = open(site).read()

# 1. the mix at the end: compressor + master gain + limiter, exactly as the app has it
pat = re.compile(r"const comp=ac\.createDynamicsCompressor\(\);.*?\n(.*?)\n", re.S)
m_app = re.search(r"(  const comp=ac\.createDynamicsCompressor\(\);[^\n]*\n  master=ac\.createGain\(\);[^\n]*)\n", app)
m_site = re.search(r"(  const comp=ac\.createDynamicsCompressor\(\);[^\n]*\n  master=ac\.createGain\(\);[^\n]*)\n", s)
if not (m_app and m_site): raise SystemExit('mix chain not found')
s = s[:m_site.start(1)] + m_app.group(1) + s[m_site.end(1):]

# 2. one output per sound, and how a sample is played
for fn in ['function out(', 'function playSample(']:
    s = take(app, s, fn)

# 3. the helper that tells how short a hit is
if 'function hitK(' not in s:
    a, b = grab(app, 'function hitK(')
    i = s.find('function playSample(')
    s = s[:i] + 'const HITK=new WeakMap();' + app[a:b] + '\n' + s[i:]

open(site, 'w').write(s)
print('ok')
