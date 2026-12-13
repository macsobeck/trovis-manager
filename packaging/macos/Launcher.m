#import <AppKit/AppKit.h>
#import <unistd.h>

int main(int argc, char **argv) {
    @autoreleasepool {
        NSURL *bin = [NSBundle.mainBundle.bundleURL URLByAppendingPathComponent:@"Contents/Helpers/TrovisService"];
        // A terminal launch with arguments exposes the same CLI as app.py.
        if (argc > 1 && strncmp(argv[1], "-psn_", 5)) {
            execv(bin.fileSystemRepresentation, argv);
            return 2;
        }
        NSTask *task = [[NSTask alloc] init];
        task.executableURL = bin;
        task.arguments = @[@"--no-browser"];
        task.standardInput = [NSFileHandle fileHandleWithNullDevice];
        NSPipe *out = [NSPipe pipe];
        task.standardOutput = out;
        task.standardError = [NSFileHandle fileHandleWithNullDevice];
        NSError *err = nil;
        if ([task launchAndReturnError:&err]) {
            // The service prints its local URL when startup has finished or an
            // existing healthy instance is available on the configured port.
            NSData *line = [out.fileHandleForReading availableData];
            NSString *text = [[[NSString alloc] initWithData:line encoding:NSUTF8StringEncoding]
                                stringByTrimmingCharactersInSet:[NSCharacterSet whitespaceAndNewlineCharacterSet]];
            NSURL *url = text ? [NSURL URLWithString:text] : nil;
            if ([url.scheme isEqual:@"http"] && [url.host isEqual:@"127.0.0.1"] &&
                [[NSWorkspace sharedWorkspace] openURL:url]) return 0;
        }
        [NSApplication sharedApplication];
        NSAlert *alert = [[NSAlert alloc] init];
        alert.messageText = @"TROVIS Web";
        alert.informativeText = err.localizedDescription ?: @"Der lokale Dienst konnte nicht geöffnet werden. Prüfe Port 8791.\n\nCould not open the local service. Check port 8791.";
        [alert runModal];
        return 1;
    }
}
