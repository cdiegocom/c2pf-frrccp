/* Largest arrival rate at which an FCFS G/G/c queue with Poisson (or lognormal renewal) arrivals and lognormal service meets P(T<=0.5 s)>=0.90, for c=2n servers.
   args: S scv nmax runs_n [arrival scv, lognormal gaps]. Common random numbers across bisection steps. Prints n and the rate. */
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <stdint.h>
static uint64_t s; static double u(){s^=s<<13;s^=s>>7;s^=s<<17;return ((s>>11)+0.5)/9007199254740992.0;}
static double *A,*B; static long N,W=100000;
static double frac(int c,double l){double h[512];for(int i=0;i<c;i++)h[i]=0;double t=0;long ok=0;
 for(long i=0;i<N;i++){t+=A[i]/l;double m=h[0];double e=(t>m?t:m)+B[i];
  int k=0;for(;;){int j=2*k+1;if(j>=c)break;if(j+1<c&&h[j+1]<h[j])j++;if(h[j]>=e)break;h[k]=h[j];k=j;}h[k]=e; /* binary heap, replace root */
  if(i>=W&&e-t<=0.5)ok++;}
 return (double)ok/(N-W);}
int main(int g,char**v){double S=atof(v[1]),q=atof(v[2]);int M=atoi(v[3]);double qa=g>5?atof(v[5]):-1,sa=qa>0?sqrt(log(1+qa)):0;N=atol(v[4])+W;A=malloc(N*8);B=malloc(N*8);s=88172645463325252ULL;for(int i=0;i<50;i++)u();
 double sg=sqrt(log(1+q)),mu=log(S)-sg*sg/2;
 for(long i=0;i<N;i++){A[i]=qa>0?exp(-sa*sa/2+sa*sqrt(-2*log(u()))*cos(6.283185307179586*u())):-log(u());B[i]=q<0?-log(u())*S:exp(mu+sg*sqrt(-2*log(u()))*cos(6.283185307179586*u()));}
 for(int n=1;n<=M;n++){int c=2*n;double lo=0,hi=c/S;for(int k=0;k<13;k++){double m=(lo+hi)/2;if(frac(c,m)>=0.90)lo=m;else hi=m;}printf("%d %.5f\n",n,lo);}
}
