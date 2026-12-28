package main
import ("fmt";"net/http";"os")
func main(){ go func(){ fmt.Println(startHub("Test DM")) }(); b:=startAssets(47310); fmt.Println("assets",b)
 http.HandleFunc("/start",func(w http.ResponseWriter,r *http.Request){ w.Header().Set("Content-Type","text/html; charset=utf-8"); d,_:=os.ReadFile(os.Args[2]); fmt.Fprintf(w,"<!DOCTYPE html><script>window.__ASSET_BASE=%q;window.__MAIN_URL=\"/\"</script>",b); w.Write(d)})
 http.HandleFunc("/",func(w http.ResponseWriter,r *http.Request){ w.Header().Set("Content-Type","text/html; charset=utf-8"); d,_:=os.ReadFile(os.Args[1]); fmt.Fprintf(w,"<!DOCTYPE html><script>window.__ASSET_BASE=%q</script>",b); w.Write(d)})
 fmt.Println(http.ListenAndServe("127.0.0.1:47312",nil)) }
