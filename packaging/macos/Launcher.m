#import <AppKit/AppKit.h>
#import <WebKit/WebKit.h>
#import <unistd.h>

@interface TrovisWindow : NSObject <NSApplicationDelegate, NSWindowDelegate, WKNavigationDelegate,
                                    WKUIDelegate, WKScriptMessageHandler>
@property(nonatomic, copy) NSArray<NSString *> *serviceArguments;
@property(nonatomic, strong) NSURL *serviceURL;
@property(nonatomic, strong) NSURLSession *session;
@property(nonatomic, strong) NSTask *serviceTask;
@property(nonatomic, strong) NSWindow *window;
@property(nonatomic, strong) WKWebView *webView;
@property(nonatomic) BOOL german;
@end

static NSURL *ServiceBinary(void) {
    return [NSBundle.mainBundle.bundleURL URLByAppendingPathComponent:@"Contents/Helpers/TrovisService"];
}

@implementation TrovisWindow

- (NSString *)local:(NSString *)german english:(NSString *)english {
    return self.german ? german : english;
}

- (BOOL)isServiceURL:(NSURL *)url {
    return [url.scheme isEqual:@"http"] && [url.host isEqual:@"127.0.0.1"] &&
           [url.port isEqual:self.serviceURL.port] && !url.user && !url.password;
}

- (void)showError:(NSString *)message {
    NSAlert *alert = [[NSAlert alloc] init];
    alert.alertStyle = NSAlertStyleWarning;
    alert.messageText = @"TROVIS Web";
    alert.informativeText = message;
    if (self.window.visible) [alert beginSheetModalForWindow:self.window completionHandler:nil];
    else [alert runModal];
}

- (void)addMenuItem:(NSString *)title action:(SEL)action key:(NSString *)key menu:(NSMenu *)menu {
    NSMenuItem *item = [menu addItemWithTitle:title action:action keyEquivalent:key];
    item.target = self;
}

- (void)installMenus {
    NSMenu *bar = [[NSMenu alloc] init];
    NSApp.mainMenu = bar;
    NSMenuItem *app = [[NSMenuItem alloc] init];
    [bar addItem:app];
    app.submenu = [[NSMenu alloc] initWithTitle:@"TROVIS Web"];
    [self addMenuItem:[self local:@"TROVIS Web beenden" english:@"Quit TROVIS Web"]
               action:@selector(quit:) key:@"q" menu:app.submenu];
    NSString *title = [self local:@"Fenster" english:@"Window"];
    NSMenuItem *window = [[NSMenuItem alloc] initWithTitle:title action:nil keyEquivalent:@""];
    [bar addItem:window];
    window.submenu = [[NSMenu alloc] initWithTitle:title];
    [self addMenuItem:[self local:@"Fenster schließen" english:@"Close Window"]
               action:@selector(quit:) key:@"w" menu:window.submenu];
    [self addMenuItem:[self local:@"Neu laden" english:@"Reload"]
               action:@selector(reload:) key:@"r" menu:window.submenu];
    [self addMenuItem:[self local:@"Im Browser öffnen" english:@"Open in Browser"]
               action:@selector(openInBrowser:) key:@"" menu:window.submenu];
}

- (void)showWindow {
    WKWebViewConfiguration *config = [[WKWebViewConfiguration alloc] init];
    [config.userContentController addScriptMessageHandler:self name:@"trovisWindow"];
    self.webView = [[WKWebView alloc] initWithFrame:NSZeroRect configuration:config];
    self.webView.UIDelegate = self;
    self.webView.navigationDelegate = self;

    self.window = [[NSWindow alloc] initWithContentRect:NSMakeRect(0, 0, 1190, 820)
                                             styleMask:NSWindowStyleMaskTitled | NSWindowStyleMaskClosable |
                                                       NSWindowStyleMaskMiniaturizable | NSWindowStyleMaskResizable
                                               backing:NSBackingStoreBuffered defer:NO];
    self.window.title = @"TROVIS MANAGER";
    self.window.releasedWhenClosed = NO;
    self.window.delegate = self;
    self.window.contentView = self.webView;
    [self.window center];
    [self.window setFrameAutosaveName:@"TROVIS Web"];
    [self.window makeKeyAndOrderFront:nil];
    [self.webView loadRequest:[NSURLRequest requestWithURL:self.serviceURL]];
    if (@available(macOS 14.0, *)) [NSApp activate];
    else [NSApp activateIgnoringOtherApps:YES];
}

- (void)applicationDidFinishLaunching:(NSNotification *)notification {
    self.german = [NSLocale.preferredLanguages.firstObject hasPrefix:@"de"];
    [self installMenus];
    NSURLSessionConfiguration *network = [NSURLSessionConfiguration ephemeralSessionConfiguration];
    network.timeoutIntervalForRequest = 5;
    self.session = [NSURLSession sessionWithConfiguration:network];

    self.serviceTask = [[NSTask alloc] init];
    self.serviceTask.executableURL = ServiceBinary();
    self.serviceTask.arguments = [self.serviceArguments arrayByAddingObject:@"--no-browser"];
    self.serviceTask.standardInput = NSFileHandle.fileHandleWithNullDevice;
    self.serviceTask.standardError = NSFileHandle.fileHandleWithNullDevice;
    NSPipe *out = [NSPipe pipe];
    self.serviceTask.standardOutput = out;
    NSError *error = nil;
    if (![self.serviceTask launchAndReturnError:&error]) {
        [self showError:error.localizedDescription];
        [NSApp terminate:nil];
        return;
    }
    dispatch_async(dispatch_get_global_queue(QOS_CLASS_USER_INITIATED, 0), ^{
        // The helper prints one URL when it has opened or found a compatible service.
        NSMutableData *line = [NSMutableData data];
        while (line.length < 1024) {
            NSData *chunk = out.fileHandleForReading.availableData;
            if (!chunk.length) break;
            [line appendData:chunk];
            if ([line rangeOfData:[@"\n" dataUsingEncoding:NSUTF8StringEncoding]
                          options:0 range:NSMakeRange(0, line.length)].location != NSNotFound) break;
        }
        NSString *text = [[[NSString alloc] initWithData:line encoding:NSUTF8StringEncoding]
                            stringByTrimmingCharactersInSet:NSCharacterSet.whitespaceAndNewlineCharacterSet];
        NSURL *url = text ? [NSURL URLWithString:text] : nil;
        dispatch_async(dispatch_get_main_queue(), ^{
            if ([url.scheme isEqual:@"http"] && [url.host isEqual:@"127.0.0.1"] && url.port && [url.path isEqual:@"/"]) {
                self.serviceURL = url;
                [self showWindow];
            } else {
                [self showError:[self local:@"Der lokale Dienst konnte nicht starten. Beende eine eventuell laufende ältere Version oder prüfe den lokalen Port."
                                     english:@"The local service could not start. Stop any running older version or check the local port."]];
                [NSApp terminate:nil];
            }
        });
    });
}

- (BOOL)applicationShouldHandleReopen:(NSApplication *)sender hasVisibleWindows:(BOOL)flag {
    [self.window makeKeyAndOrderFront:nil];
    return YES;
}

- (void)reload:(id)sender { [self.webView reload]; }

- (void)openInBrowser:(id)sender {
    if (self.serviceURL) [NSWorkspace.sharedWorkspace openURL:self.webView.URL ?: self.serviceURL];
}

- (void)quit:(id)sender { [NSApp terminate:sender]; }

- (BOOL)windowShouldClose:(NSWindow *)window {
    [self quit:window];
    return NO;
}

- (NSModalResponse)closeChoice {
    NSAlert *alert = [[NSAlert alloc] init];
    alert.messageText = [self local:@"TROVIS Web schließen?" english:@"Close TROVIS Web?"];
    alert.informativeText = [self local:@"Soll der lokale Dienst im Hintergrund weiter messen?"
                                 english:@"Should the local service keep collecting readings in the background?"];
    [alert addButtonWithTitle:[self local:@"Weiterlaufen lassen" english:@"Keep Service Running"]];
    [alert addButtonWithTitle:[self local:@"Dienst beenden" english:@"Stop Service"]];
    NSButton *cancel = [alert addButtonWithTitle:[self local:@"Abbrechen" english:@"Cancel"]];
    cancel.keyEquivalent = @"\e";
    return [alert runModal];
}

- (NSApplicationTerminateReply)applicationShouldTerminate:(NSApplication *)sender {
    if (!self.serviceURL) return NSTerminateNow;
    switch ([self closeChoice]) {
        case NSAlertFirstButtonReturn: return NSTerminateNow;
        case NSAlertSecondButtonReturn: break;
        default: return NSTerminateCancel;
    }

    NSURL *url = [NSURL URLWithString:@"/api/quit" relativeToURL:self.serviceURL];
    NSMutableURLRequest *request = [NSMutableURLRequest requestWithURL:url];
    request.HTTPMethod = @"POST";
    [request setValue:@"application/json" forHTTPHeaderField:@"Content-Type"];
    request.HTTPBody = [@"{}" dataUsingEncoding:NSUTF8StringEncoding];
    [[self.session dataTaskWithRequest:request completionHandler:^(NSData *data, NSURLResponse *response, NSError *error) {
        BOOL stopped = [(NSHTTPURLResponse *)response statusCode] == 200 ||
                       ([error.domain isEqual:NSURLErrorDomain] && error.code == NSURLErrorCannotConnectToHost);
        NSDictionary *details = data ? [NSJSONSerialization JSONObjectWithData:data options:0 error:nil] : nil;
        dispatch_async(dispatch_get_main_queue(), ^{
            [sender replyToApplicationShouldTerminate:stopped];
            if (stopped) return;
            NSString *message = [details isKindOfClass:NSDictionary.class] && [details[@"error"] isEqual:@"JOB_ACTIVE"]
                ? [self local:@"Warte, bis die laufenden Aufträge abgeschlossen sind." english:@"Wait for the active jobs to finish."]
                : [self local:@"Der lokale Dienst konnte nicht beendet werden." english:@"The local service could not be stopped."];
            [self showError:message];
        });
    }] resume];
    return NSTerminateLater;
}

- (void)userContentController:(WKUserContentController *)controller didReceiveScriptMessage:(WKScriptMessage *)message {
    if (!message.frameInfo.mainFrame || ![self isServiceURL:message.frameInfo.request.URL] ||
        ![message.body isKindOfClass:NSDictionary.class]) return;
    NSDictionary *body = message.body;
    NSString *language = body[@"language"];
    if ([language isEqual:@"de"] || [language isEqual:@"en"]) {
        BOOL german = [language isEqual:@"de"];
        if (german != self.german) {
            self.german = german;
            [self installMenus];
        }
    }
    if ([body[@"action"] isEqual:@"close"]) [self quit:nil];
}

- (void)saveDownload:(NSURL *)url {
    [[self.session dataTaskWithURL:url completionHandler:^(NSData *data, NSURLResponse *response, NSError *error) {
        dispatch_async(dispatch_get_main_queue(), ^{
            if (error || [(NSHTTPURLResponse *)response statusCode] != 200 ||
                !data.length || ![self isServiceURL:response.URL]) {
                [self showError:[self local:@"Die Datei konnte nicht geladen werden." english:@"The file could not be downloaded."]];
                return;
            }
            NSSavePanel *panel = [NSSavePanel savePanel];
            panel.nameFieldStringValue = response.suggestedFilename.lastPathComponent ?: @"TROVIS";
            [panel beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse result) {
                NSError *writeError = nil;
                if (result == NSModalResponseOK && ![data writeToURL:panel.URL options:NSDataWritingAtomic error:&writeError]) {
                    [self showError:writeError.localizedDescription];
                }
            }];
        });
    }] resume];
}

- (void)webView:(WKWebView *)webView decidePolicyForNavigationAction:(WKNavigationAction *)action
 decisionHandler:(void (^)(WKNavigationActionPolicy))decision {
    NSURL *url = action.request.URL;
    if (![self isServiceURL:url]) {
        decision(WKNavigationActionPolicyCancel);
        return;
    }
    NSString *path = url.path;
    if ([path hasPrefix:@"/api/config/files/"] ||
        ([path hasPrefix:@"/api/native-config/"] && [path hasSuffix:@"/file"])) {
        decision(WKNavigationActionPolicyCancel);
        [self saveDownload:url];
        return;
    }
    decision(WKNavigationActionPolicyAllow);
}

- (void)webView:(WKWebView *)webView runJavaScriptConfirmPanelWithMessage:(NSString *)message
 initiatedByFrame:(WKFrameInfo *)frame completionHandler:(void (^)(BOOL))completion {
    if (![self isServiceURL:frame.request.URL]) {
        completion(NO);
        return;
    }
    NSAlert *alert = [[NSAlert alloc] init];
    alert.messageText = @"TROVIS Web";
    alert.informativeText = message;
    [alert addButtonWithTitle:[self local:@"Bestätigen" english:@"Confirm"]];
    NSButton *cancel = [alert addButtonWithTitle:[self local:@"Abbrechen" english:@"Cancel"]];
    cancel.keyEquivalent = @"\e";
    alert.buttons.firstObject.keyEquivalent = @"";
    [alert beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse result) {
        completion(result == NSAlertFirstButtonReturn);
    }];
}

- (void)webView:(WKWebView *)webView runOpenPanelWithParameters:(WKOpenPanelParameters *)parameters
 initiatedByFrame:(WKFrameInfo *)frame completionHandler:(void (^)(NSArray<NSURL *> *))completion {
    if (![self isServiceURL:frame.request.URL]) {
        completion(nil);
        return;
    }
    NSOpenPanel *panel = [NSOpenPanel openPanel];
    panel.canChooseDirectories = parameters.allowsDirectories;
    panel.allowsMultipleSelection = parameters.allowsMultipleSelection;
    [panel beginSheetModalForWindow:self.window completionHandler:^(NSModalResponse result) {
        completion(result == NSModalResponseOK ? panel.URLs : nil);
    }];
}

@end

int main(int argc, char **argv) {
    @autoreleasepool {
        NSMutableArray<NSString *> *arguments = [NSMutableArray array];
        BOOL showWindow = argc > 1 && !strcmp(argv[1], "--window");
        for (int i = showWindow ? 2 : 1; i < argc; i++) {
            if (strncmp(argv[i], "-psn_", 5)) [arguments addObject:@(argv[i])];
        }
        // Explicit CLI arguments retain the same interface as app.py.
        if (!showWindow && arguments.count) {
            execv(ServiceBinary().fileSystemRepresentation, argv);
            return 2;
        }
        __attribute__((objc_precise_lifetime)) TrovisWindow *delegate = [[TrovisWindow alloc] init];
        delegate.serviceArguments = arguments;
        NSApplication *app = NSApplication.sharedApplication;
        app.activationPolicy = NSApplicationActivationPolicyRegular;
        app.delegate = delegate;
        [app run];
    }
    return 0;
}
