#include <stdio.h>
#ifdef _WIN32
#include <windows.h>
#endif
int wcw_diag_enabled(int category) {
    int v[6]={0};
#ifdef _WIN32
    wchar_t path[32768];
    DWORD n=GetModuleFileNameW(NULL,path,32768);
    if(!n || n>=32768) return 0;
    while(n && path[n-1]!=L'\\') --n;
    if(n+16>=32768) return 0;
    const wchar_t name[]=L"diagnostics.ini";
    for(unsigned i=0;i<sizeof(name)/sizeof(name[0]);++i) path[n+i]=name[i];
    FILE *f=_wfopen(path,L"r");
#else
    FILE *f=fopen("diagnostics.ini","r");
#endif
    if(!f) return 0;
    for(int i=0;i<6;i++) if(fscanf(f,"%d",&v[i])!=1) break;
    fclose(f);
    return category>0 && category<6 && v[0]==1 && v[category]==1;
}
