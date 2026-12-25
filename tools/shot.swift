// Headless look at the game in the Mac's own web view. usage: shot <url> <script.js> <outdir> [w h]. In the script: await save('name') writes the canvas as a jpg, await page('name') the whole page with menus and display.
import WebKit
class D:NSObject,WKNavigationDelegate,WKScriptMessageHandler{
 let a=CommandLine.arguments;var w:WKWebView!,win:NSWindow!
 func go(){let c=WKWebViewConfiguration();c.userContentController.add(self,name:"out")
  c.userContentController.addUserScript(WKUserScript(source:"for(const k of['error','warn']){const o=console[k];console[k]=(...x)=>{webkit.messageHandlers.out.postMessage({log:k+': '+x.map(String).join(' ').slice(0,900)});o(...x)}}addEventListener('error',e=>webkit.messageHandlers.out.postMessage({log:'uncaught '+e.message}));",injectionTime:.atDocumentStart,forMainFrameOnly:true))
  let W=a.count>4 ? Double(a[4])!:1280,H=a.count>5 ? Double(a[5])!:720,r=NSRect(x:0,y:0,width:W,height:H)
  w=WKWebView(frame:r,configuration:c);w.navigationDelegate=self;win=NSWindow(contentRect:r,styleMask:.borderless,backing:.buffered,defer:false);win.contentView=w
  w.load(URLRequest(url:URL(string:a[1])!));DispatchQueue.main.asyncAfter(deadline:.now()+55){print("TIMEOUT");exit(2)}}
 func webView(_ v:WKWebView,didFinish n:WKNavigation!){let js=try! String(contentsOfFile:a[2],encoding:.utf8)
  let pre="const page=n=>new Promise(r=>{window.__snap=r;webkit.messageHandlers.out.postMessage({page:n})});const t0=performance.now();while(!window.__game&&!window.__err&&performance.now()-t0<60000)await new Promise(r=>setTimeout(r,100));if(!window.__game)return 'no game '+(window.__err||'');const save=async n=>{const c=document.querySelector('#c');webkit.messageHandlers.out.postMessage({name:n,data:c.toDataURL('image/jpeg',.9)})};const g=window.__game,gl=g.rn.getContext();const loaded=Math.round(performance.now());\n"
  v.callAsyncJavaScript(pre+js,arguments:[:],in:nil,in:.page){r in switch r{case .success(let x):print("RESULT",x);case .failure(let e):print("FAIL",(e as NSError).userInfo)};exit(0)}}
 func webViewWebContentProcessDidTerminate(_ v:WKWebView){print("WEB PROCESS DIED");exit(3)}
 func userContentController(_ u:WKUserContentController,didReceive m:WKScriptMessage){guard let b=m.body as? [String:Any] else{return};if let l=b["log"]{print(l)};if let n=b["page"] as? String{let c=WKSnapshotConfiguration();w.takeSnapshot(with:c){i,_ in if let t=i?.tiffRepresentation,let r=NSBitmapImageRep(data:t),let j=r.representation(using:.jpeg,properties:[.compressionFactor:0.85]){try? j.write(to:URL(fileURLWithPath:self.a[3]+"/"+n+".jpg"))};self.w.evaluateJavaScript("window.__snap&&__snap()")}};if let n=b["name"] as? String,let d=b["data"] as? String,let i=d.firstIndex(of:","){try? Data(base64Encoded:String(d[d.index(after:i)...]))?.write(to:URL(fileURLWithPath:a[3]+"/"+n+".jpg"))}}}
let app=NSApplication.shared;app.setActivationPolicy(.prohibited);let d=D();d.go();app.run()
