/* event simulation of FCFS M/M/c; prints the mean over R independent runs and the standard error. args: lambda c S T runs n warm */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static uint64_t s; static double u(){s^=s<<13;s^=s>>7;s^=s<<17;return ((s>>11)+0.5)/9007199254740992.0;}
int main(int g,char**v){double l=atof(v[1]),S=atof(v[3]),T=atof(v[4]);int c=atoi(v[2]),R=atoi(v[5]);long n=atol(v[6]),w=atol(v[7]);
double m=0,q=0;for(int r=0;r<R;r++){s=88172645463325252ULL+7919ULL*(r+1);for(int i=0;i<50;i++)u();double h[256]={0},t=0;long ok=0;
for(long i=0;i<n+w;i++){t-=log(u())/l;int k=0;for(int j=1;j<c;j++)if(h[j]<h[k])k=j;double e=(t>h[k]?t:h[k])-log(u())*S;h[k]=e;if(i>=w&&e-t<=T)ok++;}
double p=(double)ok/n;m+=p;q+=p*p;}m/=R;q=sqrt((q/R-m*m)/(R-1));printf("%.5f %.5f\n",m,q);}
