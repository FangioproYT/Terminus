#!/usr/bin/env python3
"""Mirror the Terminus on-screen log into Documents/terminus-log.txt so the
result of a sideloaded, marker-autorun test can be pulled off the device with
`pymobiledevice3 apps pull com.0xjohnny.Terminus Documents/terminus-log.txt`."""
from __future__ import annotations
import pathlib, sys

OLD = '''- (void)appendNow:(NSString *)line
{
    self.output.text = [self.output.text stringByAppendingFormat:@"%@\\n", line];
    [self.output scrollRangeToVisible:NSMakeRange(self.output.text.length, 0)];
}'''

NEW = '''- (void)appendNow:(NSString *)line
{
    self.output.text = [self.output.text stringByAppendingFormat:@"%@\\n", line];
    [self.output scrollRangeToVisible:NSMakeRange(self.output.text.length, 0)];
    NSString *logPath = [NSSearchPathForDirectoriesInDomains(NSDocumentDirectory,
        NSUserDomainMask, YES).firstObject
        stringByAppendingPathComponent:@"terminus-log.txt"];
    if (![NSFileManager.defaultManager fileExistsAtPath:logPath]) {
        [NSFileManager.defaultManager createFileAtPath:logPath contents:nil attributes:nil];
    }
    NSFileHandle *handle = [NSFileHandle fileHandleForWritingAtPath:logPath];
    if (handle) {
        [handle seekToEndOfFile];
        [handle writeData:[[line stringByAppendingString:@"\\n"]
            dataUsingEncoding:NSUTF8StringEncoding]];
        [handle closeFile];
    }
}'''

def main() -> int:
    path = pathlib.Path("src/main.m")
    if not path.is_file():
        print("error: src/main.m missing (run from repo root)", file=sys.stderr)
        return 1
    text = path.read_text()
    if "terminus-log.txt" in text:
        print("src/main.m: already patched")
        return 0
    if text.count(OLD) != 1:
        print(f"error: anchor count {text.count(OLD)}", file=sys.stderr)
        return 1
    path.write_text(text.replace(OLD, NEW, 1))
    print("patched src/main.m")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
