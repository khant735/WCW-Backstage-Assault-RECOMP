#define WIN32_LEAN_AND_MEAN
#define NOMINMAX
#include <winsock2.h>
#include <windows.h>
#include <filesystem>
#include <fstream>
#include <future>
#include <chrono>
#include <string>
#include <sstream>
#include <iomanip>
#include <array>
#include <algorithm>
#include <cwchar>

namespace {
using Clock = std::chrono::steady_clock;
using U = unsigned long long;
namespace fs = std::filesystem;
constexpr const char* fields[] = {"openbios","ram_bytes","frame","arena_bytes","used_bytes",
    "free_bytes","overhead_bytes","used_blocks","free_blocks","largest_free",
    "above_2m_blocks","highest_used_header","vram_bytes","heap_valid"};
struct Sample {
    std::array<U,14> v{};
    std::wstring error;
    Clock::time_point time = Clock::now();
};
bool number(const std::string& s,const char* key,U& value) {
    std::string token = std::string("\"")+key+"\":";
    auto pos = s.find(token);
    if(pos == std::string::npos) return false;
    pos += token.size();
    try { size_t n; value=std::stoull(s.substr(pos),&n);
        return n && pos+n<s.size() && (s[pos+n]==',' || s[pos+n]=='}');
    } catch(...) { return false; }
}
Sample query() {
    Sample a;
    WSADATA w{};
    if(WSAStartup(MAKEWORD(2,2), &w)) { a.error=L"Network initialization failed.";return a; }
    SOCKET sock=socket(AF_INET,SOCK_STREAM,IPPROTO_TCP);
    if(sock!=INVALID_SOCKET) {
        DWORD timeout=1500;
        setsockopt(sock,SOL_SOCKET,SO_RCVTIMEO,(const char*)&timeout,sizeof(timeout));
        setsockopt(sock,SOL_SOCKET,SO_SNDTIMEO,(const char*)&timeout,sizeof(timeout));
        sockaddr_in addr{};addr.sin_family=AF_INET;addr.sin_port=htons(4370);
        addr.sin_addr.s_addr=htonl(INADDR_LOOPBACK);
        if(connect(sock,(sockaddr*)&addr,sizeof(addr))==0) {
            const char req[]="{\"id\":1,\"cmd\":\"wcw_heap_stats\"}\n";
            std::string response;
            if(send(sock,req,sizeof(req)-1,0)==sizeof(req)-1) {
                char buf[1024];int n;
                while(response.size()<4096 && response.find('\n')==std::string::npos &&
                      (n=recv(sock,buf,sizeof(buf),0))>0) response.append(buf,n);
            }
            if(response.find("\"ok\":true")!=std::string::npos) {
                bool valid=true;
                for(size_t i=0;i<a.v.size();i++) valid=number(response,fields[i],a.v[i])&&valid;
                if(!valid || a.v[0]!=1 || (a.v[1]!=2097152 && a.v[1]!=8388608 && a.v[1]!=16777216) ||
                    (a.v[12]!=1048576 && a.v[12]!=2097152) ||
                    a.v[13]>1 || (a.v[13] && a.v[3]!=a.v[4]+a.v[5]+a.v[6])) a.error=L"Invalid benchmark reply.";
            } else if(response.find("OpenBIOS required")!=std::string::npos)
                a.error=L"Rejected: active BIOS is not OpenBIOS.";
            else if(response.find("heap not initialized or invalid")!=std::string::npos)
                a.error=L"Primary heap not initialized or invalid; waiting for a valid sample.";
            else if(response.find("unknown command")!=std::string::npos)
                a.error=L"Game build does not include the benchmark command.";
            else a.error=L"No sample (game busy or disconnected).";
        } else a.error=L"Waiting for game on localhost:4370.";
        closesocket(sock);
    } else a.error=L"Unable to create socket.";
    WSACleanup();
    a.time=Clock::now();
    return a;
}
HWND window=nullptr, status=nullptr, stage=nullptr, start=nullptr, stop=nullptr;
fs::path folder, csvpath;
std::ofstream csv;
std::future<Sample> pending;
Clock::time_point nextPoll, origin;
Sample previous;
bool havePrevious=false;
U mode=0, peak=0, minFree=0, peakAbove=0, samples=0;
const wchar_t* stages[]={L"Main menu",L"Create a Wrestler",L"Match loading",L"Gameplay",L"Return to menu",L"Other"};
const char* stageNames[]={"menu","caw","loading","gameplay","return","other"};
HWND ctl(HWND h,const wchar_t* cls,const wchar_t* label,DWORD style,int x,int y,int w,int height,int id=0) {
    auto c=CreateWindowW(cls,label,WS_CHILD|WS_VISIBLE|style,x,y,w,height,h,(HMENU)(INT_PTR)id,GetModuleHandleW(nullptr),nullptr);
    SendMessageW(c,WM_SETFONT,(WPARAM)GetStockObject(DEFAULT_GUI_FONT),TRUE);return c;
}
void finish() {
    if(csv.is_open()) csv.close();
    EnableWindow(start,TRUE);EnableWindow(stop,FALSE);
}
void consume(const Sample& a) {
    if(!a.error.empty()) {
        havePrevious=false;
        SetWindowTextW(status,a.error.c_str());
        if(csv.is_open() && a.time>=origin) { csv<<std::chrono::duration<double>(a.time-origin).count()<<",gap"; for(int i=0;i<15;++i)csv<<',';csv<<'\n';csv.flush(); }
        return;
    }
    double hz=-1;
    if(havePrevious && a.v[1]==previous.v[1] && a.v[2]>=previous.v[2]) {
        double dt=std::chrono::duration<double>(a.time-previous.time).count();
        if(dt>0) hz=(a.v[2]-previous.v[2])/dt;
    }
    if(mode!=a.v[1] || (mode && a.v[2]<previous.v[2])) {
        if(csv.is_open() && mode) finish();
        mode=a.v[1];peak=0;minFree=0;peakAbove=0;samples=0;
    }
    if(a.v[13]) {
        peak=std::max(peak,a.v[4]);minFree=samples?std::min(minFree,a.v[5]):a.v[5];
        peakAbove=std::max(peakAbove,a.v[10]);++samples;
    }
    previous=a;havePrevious=true;
    std::wostringstream t;
    t<<L"OpenBIOS  |  Live main RAM: "<<a.v[1]/1048576<<L" MiB\r\n"
      <<L"Physical GPU VRAM: "<<a.v[12]/1048576<<L" MiB (capacity, not use)\r\n";
    if(a.v[13]) t<<L"Primary game heap: "<<a.v[3]/1024<<L" KiB\r\n"
      <<L"Allocated payload: "<<a.v[4]/1024<<L" KiB   |   Free: "<<a.v[5]/1024<<L" KiB\r\n"
      <<L"Metadata / padding: "<<a.v[6]/1024<<L" KiB\r\n"
      <<L"Allocated / free blocks: "<<a.v[7]<<L" / "<<a.v[8]<<L"\r\n"
      <<L"Largest free block: "<<a.v[9]/1024<<L" KiB\r\n"
      <<L"Allocated block headers above 2 MiB: "<<a.v[10]<<L"\r\n"
      <<L"Highest allocated header: 0x"<<std::hex<<a.v[11]<<std::dec<<L"\r\n";
    else t<<L"Primary game heap: unavailable (capacity is still verified)\r\n";
    t<<L"Emulated frames/sec: ";
    if(hz>=0)t<<std::fixed<<std::setprecision(1)<<hz;else t<<L"Waiting";
    t<<L" (not render FPS)\r\n\r\n";
    if(samples) t<<L"Session peak allocated: "<<peak/1024<<L" KiB   |   Min free: "<<minFree/1024<<L" KiB\r\n"
      <<L"Peak blocks above 2 MiB: "<<peakAbove<<L"   |   Samples: "<<samples;
    if(csv.is_open() && a.time>=origin) {
        int sel=(int)SendMessageW(stage,CB_GETCURSEL,0,0);
        csv<<std::fixed<<std::setprecision(3)<<std::chrono::duration<double>(a.time-origin).count()<<','<<stageNames[sel>=0&&sel<6?sel:5];
        for(size_t i=0;i<a.v.size();++i) {
            csv<<',';
            if(a.v[13] || i<3 || i>=12) csv<<a.v[i];
        }
        csv<<',';if(hz>=0)csv<<hz;csv<<'\n';csv.flush();
        if(!csv){finish();t<<L"\r\nCSV write failed.";}
        else t<<L"\r\nRecording: "<<csvpath.filename().wstring();
    } else if(!csvpath.empty()) t<<L"\r\nLast CSV: "<<csvpath.filename().wstring();
    SetWindowTextW(status,t.str().c_str());
}
LRESULT CALLBACK proc(HWND h,UINT msg,WPARAM w,LPARAM l) {
    switch(msg) {
    case WM_TIMER:
        if(pending.valid() && pending.wait_for(std::chrono::seconds(0))==std::future_status::ready) {
            try{consume(pending.get());}catch(...){SetWindowTextW(status,L"Sample failed.");}
        }
        if(!pending.valid() && Clock::now()>=nextPoll) {
            nextPoll=Clock::now()+std::chrono::seconds(1);
            try{pending=std::async(std::launch::async,query);}catch(...){SetWindowTextW(status,L"Unable to start sample.");}
        }return 0;
    case WM_COMMAND:
        if(LOWORD(w)==1 && !csv.is_open()) {
            SYSTEMTIME st;GetLocalTime(&st);
            wchar_t name[120];
            swprintf(name,120,L"heap-benchmark-%04u%02u%02u-%02u%02u%02u-%03u.csv",
                st.wYear,st.wMonth,st.wDay,st.wHour,st.wMinute,st.wSecond,st.wMilliseconds);
            csvpath=folder/name;csv.clear();csv.open(csvpath);
            if(!csv){MessageBoxW(h,L"Cannot create CSV beside the game.",L"Benchmark",MB_ICONERROR);return 0;}
            csv<<"elapsed_s,stage";
            for(auto f:fields)csv<<','<<f;
            csv<<",emulated_frames_per_second\n";csv.flush();
            origin=Clock::now();mode=0;havePrevious=false;samples=0;
            EnableWindow(start,FALSE);EnableWindow(stop,TRUE);
        } else if(LOWORD(w)==2) finish();
        return 0;
    case WM_DESTROY:
        KillTimer(h,1);finish();window=nullptr;return 0;
    }
    return DefWindowProcW(h,msg,w,l);
}
}
void OpenHeapBenchmark(HWND owner,const std::filesystem::path& gameDir) {
    if(window){ShowWindow(window,SW_SHOW);SetForegroundWindow(window);return;}
    folder=gameDir;
    WNDCLASSW wc{};wc.lpfnWndProc=proc;wc.hInstance=GetModuleHandleW(nullptr);
    wc.hCursor=LoadCursor(nullptr,IDC_ARROW);wc.hbrBackground=(HBRUSH)(COLOR_WINDOW+1);
    wc.lpszClassName=L"WCWHeapBenchmark";RegisterClassW(&wc);
    window=CreateWindowW(wc.lpszClassName,L"WCW - OpenBIOS RAM / heap benchmark",WS_OVERLAPPED|WS_CAPTION|WS_SYSMENU,
                        CW_USEDEFAULT,CW_USEDEFAULT,660,420,owner,nullptr,wc.hInstance,nullptr);
    if(!window)return;
    status=ctl(window,L"STATIC",L"Waiting for game...",0,20,15,600,275);
    ctl(window,L"STATIC",L"Test stage:",0,20,290,80,25);
    stage=ctl(window,L"COMBOBOX",L"",CBS_DROPDOWNLIST|WS_TABSTOP,105,287,220,180);
    for(auto s:stages)SendMessageW(stage,CB_ADDSTRING,0,(LPARAM)s);
    SendMessageW(stage,CB_SETCURSEL,0,0);
    start=ctl(window,L"BUTTON",L"Start CSV",WS_TABSTOP,335,287,130,30,1);
    stop=ctl(window,L"BUTTON",L"Stop CSV",WS_TABSTOP,475,287,130,30,2);
    EnableWindow(stop,FALSE);
    ctl(window,L"STATIC",L"Cold boot each RAM mode. Keep the same settings, match and actions.",0,20,340,610,26);
    mode=0;havePrevious=false;csvpath.clear();nextPoll=Clock::now();
    if(pending.valid()) { try { pending.get(); } catch(...) {} }
    SetTimer(window,1,100,nullptr);ShowWindow(window,SW_SHOW);
}
