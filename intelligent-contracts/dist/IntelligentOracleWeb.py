# { "Depends": "py-genlayer:kzybg95x1gn21dw72m7hyg0maaap04n4nx55j9yt6fkdqxtz6bz0" }

# GENERATED FILE. Do not edit by hand: change intelligent-contracts/src/ and run
# `python3 intelligent-contracts/build.py`.
#
# Runner: py-genlayer kzybg95x… is the Python runner shipped in GenVM v0.6.0-rc17, the
# GenVM that GenLayer node v0.6.1 runs on Bradbury Phase 3 and Clarke.

import base64
import json
import re
import zlib
from dataclasses import dataclass
from datetime import datetime,timedelta,timezone
from urllib.parse import quote,urlparse
import genlayer as gl
from genlayer.storage import DynArray,TreeMap
from genlayer.types import Address,u32,u64
exec(zlib.decompress(base64.b85decode('c-p;u*>dB^cHp!071{FiO+bQJq-t$YP#XZjMSDrCUM|JU07+0n7YVQdP%4#L5p^9C^8xlecqV4EXU2}0@q_1O7CRh{sP^@T)DPTW@Hx3)BUM$`%XCzWKrSawo;-VI!Z|xTIU6|NojP{cX&AI8ANzFO5p`YX?ASbHb^I}{>z<j%=N;#`3zg|}T6=hS1m*B|z}}&J>`lmE;`&o1aWA!*7su|Ur|OaG#~!(yR<382SFsm4Q4~hXWaAE6-IF`f?tVk%06eT7B;K1ufk#zeUo#DOs9VORm$*q1DW*opZsJnyI1D^>ea)W`KlXz-af6YkSX!Jwx5!HtQ9!KqH9Ox?jP^iZyU^EOUlUI;b{6>g@c>GrTX#71264EEMjpqRqiY)F8Po+3vjU?;NqplcS4xS(Y8b7mmrJ6qpS<eYCr8fU)p5gtvZKy1u4n#@rfpbXgR&pGJ~(sEowIM8#z54c8>@h6h2DIsK^V>4ssGj+jKi7h2g<cOU3j=8mVqQ;uOy5pRRQ<NpDSu*8s2!3!YLbs39$q<DP3P{7#4xz$g9lUWOSv_U-jJWw|)Fm-TrFp;$pkf-_##HqMD_8Q(&6O##NHcV<@__?l<bTv52N~H;O%_q1H{qt^{5(4M%_iu`6>oxvIqTsh=qH5mkHDJ~T09$?rqScC9a8b=IH~akOcLa*PXWKyPktpaPcE>^;%@DL0s$I-Dj0cZyRUD}b6No<&v6nRl6t&@>~EDcP;*!j#w7CNLQwQ$R|<02ag003tGO@q)3yvqHD5lxw@u!b?%*FeTq2F$XX>Ljb0gQWF;wUW!YZXWY@1H}e1~g(3{9v7eZ#ZZIapFq|r;SPHewIpHE1g)>iy+#78kCSH*E?o^fv3gPfj&v*lWVn!I0P=aibXD_i{8(Gm3A(7K8Sop<!o^m21=&~f_v;>m9fvuL2M9SL?$wqEe&Mt!84d6xbxU4-^NERde;D<O224jDe<OPd8E-N)`me*>WY8GEIkPNdj@q@8K@8GQgZxMgJ7mRHi#&!+)rm<_-0?ge#f&poa7ej?=%Ed*z*}K2E==W7v;fsqJ)y$r)H@0eh00JsccML=sX6lY(RETTdn~^t9h{JyTFvvj`s5+!L6Nk?P*A-fEK>}sYXd%fUy0Wpxi`hKp6`B{si^v<e@yPcL#@cEn^5#<);L=@&^P*aPJfgYcy|mb)f;lH1ATn44NwkO)kX+Q%>7YneED*9#0N<M?{W9#{C6;l(qbaZkcGjl;%m<j3!5->-u^3pO2LD}V@>Jfi(bNlo!n+{sOcR<t-RkFg=jO`$9DSVE!^{qUgKfA8rrvCx+!7!^k_K1-pAvuORVGn5^W$)WQk*DOHsfEyjJK*)y;`NJ)R@UzKbV9#A)E|q%d|bOG7#olsH=cLshJwBxUsBJicQ!&lQ*D7ZZd(&PaM1nVaY2J>C`-jB{pJj4~|vI=9ybrF-Hw1Ea1BFz#Wex7&N20xms9F&Ezdp6wGYW0tWXeQdPTtbkcAJ$0yx^<up&uoI%6vItGP>8w@=_&l|8+;?10Iz+*@oI%eY#47fqPYtUP1bI%=5{lMe)|K#vhw{vnl!0zY9s<E_(A+MjF9CqyQ2PfYiJK$D?H-Q&XS!f;}o_u@QIR_t+*{i7^Ct2n3_a}&%8{CG7N}+gQHo^B8w9ZUBZ8C5ti5CqnBUl89`8Uph_3HrUc}%o223i5U_TXUaN9K2#FZApQdp~=12ro~o{DqHumKJou5i_1ttNg9gFm}Y_xnrLkH_nY(b@TDFr<*%Z;0LN0$3)(b3qSIdQ5cMURF0WToJwU{r*p^IDLCwDhm-|l4|_;`7`VXpy5PckI$(hn{UBjh8b>QspxIV6aKjPGJ(+<nBtwt50T{u=yY!;UhMK{w?i%K<k(+YX69gYDB?-}Z2Oy9esUibFsoM-V`pClrFsU;zdmzm2ELP@742Nm2c?JA*h0Y@nEd<bHFmt2VUNZ2<R4pjAdNbc4@sp`nZqdrO7<=&uiV<eHT{=OBAeEZzZ%d;`ehkFAB%*puCcZZv$KVcTT~I|kDyK@Pp{>Lmsgr~unTEmTQs<`VjO@h*#==&vP~($ByPcau8RnrONw?&>;B<Tam8@~7p{%Ofie4Er5Nv~Em`1Otvd~{L(O)|37bj(^d&Z7N%>-rxN|z)zVdhhjbO<-{QsOQV#uPM=QmWA|%y$M#Vg;x|Z%{(eTcfATBeF@M7{J7s<y#sy1|p^|T{=Ni1^13)^)Ot3xd{9p!O-M^;%I=hk~*U+y-<=HN-M;4j47B-5cGoZ`5KrJi$`uCCX*+`k>rJFG5zTBAIars4OgtV_27yhp?^}WEAfB@JW$K=06IB14sz~;i*AWUXR0{2;tav1Mb5Jclb;kl3npcz!{r5~omUD#%y7D3(#k!c2NXm5W6FTL#d*)9y~-<IsocvL<W+Fz{Dk>sO!B2yhQl2{Fojt-W>X-mjC*c2$1)HqxCFp;;9Ae;VFdm#$-oi>TVe4<ZrC6ka9=|(UWs%(-q25so|)rp@<6zh<D3(133N&m<RGvx$(8qj2C$722<S1#P$tl|H<*W0e{{>}lXoF<bZKOC$vGS==yHt+AT%7bV-yF9J|=OURN`dg6;fA_h>ny9>5t^4LIS~F`$n(NL)bH%M+YNTWX%1F3wj6Qz`Xl<hMxQH#G^%AIT$aNIg^HAlwC2sFpYh6uc~G4p`f3XCNKpBH6aFM&`*uL(<5ljyhB+?wJK1wShR%Jk_(vOcgj#(az2-EEQ~<*NR{DtAlIKw4k$eHgTZwO4vWUa)0K>HAbhW-UO9fi7M>g6;=Wu(1Z)mY{?xrKQes6pC&xiH=a=bn<i}2@x(p(n@A)cJB5$$?#)5hUWLDNl@9=K5r>8r@>7ja4D|l{tYn87;byL_ds#{AsmFjJ6Nlog<%Zi5TwpLabdY=EOzF+1u{dAd(R6kg`2>Qzh$f2L#7aZg;8n~B{=fwle?G1nl#?YE4nDZ~1c$ow|{?FH?;YA^XRLa1srM#nENL*XOw56jcsaG%B3k6bwO5B(<Q2iA1;Egn4wj#&Pb<L+z;At!k#^XU?SwbCMB>Q6xiuuyDm6I#ywetB?!8qBvDXUjx60EOb2UFDJ_5sU#0*P`Zd`e4E8Yk}=8$HW}d<L(W8ZIGQ!-iogD^-4R&LYPN&guxb8k2J1ecauvT*`~KUh;zdg+VDJwZRjls~VRR=WhI(3F1_lM<F=kEAqk`FiqqRUVFE(p{PhLoJi9Eas(hYUQ+Sic%uRDFTns6=V1Vj7|-Vz6cdP4eTY?gLhKXX+Tr1mMj5gMlS8-U#^s4SwghDV{N$MD&X!WTO||YAD-z*miA1Zi;!J=Y18DnkWUgEc>`4j>+3qd{jjA*P!x{$QyaFVao;0P>mgQ`Xw4G|Ts@`)S!bTq=TL5HL%qU|&TgY*aM;qL&(XF1{H+o_a?J0muoxes;->LTd$b!IWyd`hgAlc|Cn^^0E(?)ZEo=>xL=oqys|1T>Br`BZom|}7F<iI&THy)SEZI<@hDYuqMoqXY`*>cX=h`fw}#2h(LbnZ_*Wk`D$7uAc4<l-W@xR_jAM5Mp<)0e$p!4nkqH-A!gcYoU3`w5!Czy94l__#kk!unz_Mcv(#O&)y-{dRlR?XS%3rn@~^8etRQeG0;s3Jk!IK7Ms%IcFuTx3>FVD_`pu7vsB{R@=E}&lP;F;;Z`gPvVu;suvf(l;E6m+dKuT+|_DTy#}poPxRVj_<5#(rG526f1%Z?J34gY%}-99GqZbgc5Y0f@U0hMR6V3aVv*q{vEX0BCRT@7NAS}n)^}t?Ml)iclTl2@WLzcV8fk>2aY`I$;&h4g9hs0OnQW34xg?h{xgtLKf$Wn5@|sM^3<A=lQxcFL$xDz6a@Had#A-f?$vHW<Nj!qT$M6%7_=<ElNq0oLW72Jq?u2xIAl-e^JtW;3SOU_GN%w|y-;!%`L%t>7ZjxJaLCFRc`-Z9@N$c?Y(>73q#&b+n>XcA$PQ1tu!2_Tbc)>K63(p#Emfg-FG=!IJcmYpg5sT+hI7P>XHH*EOFW>9%{?>~^c*G<$CQo%*gQw&M%XaYT3KTy)KZfT?xQO8K2|oJQSo#zJ`fuRr83TRIhJOyvo_~3j!1D`u4txgqD~|gJv=F>~32)<YI&~4`zrrdv@`9;1!AeEGM*<A)6vb0FzJljR@ciQfv>67==)i5z4N)SSe|Y!rWFrCb!@ED0CF9{VE&LC;!mRUu#0dmrKHP_Qe}u2I^!4Au>u>=uc;i2XS9b;zi@`ua$uAg4FXql9{Te&J8BN_8ynKQ4nzD7-!tx&%?i8L4B+_Cw1Q`A$cKSVpiQs=99>AG{icuIL5eJO;@Bn|{346mIc$(nTggvopUe6n_7T^gAl-~b2f{&40@oRYB%n<=zH*kL7fr6(j=+w(fB$4`11kNzd1h=ffJpeZtml8Lt#@;38n)iQ6g|wb`&Etl7)-diKe<jxEt7l?acB(HpUGLXHmqQSlXoJxe*g4e?6s7j8rft0cllOo6{=a_s^}l}q-~av(-~ajh|AuS#{(pXW_y0b;`>Wsn#jk(+7k{v!YD(?-a}5{l!@K|T;oYCS|34JVUhHV}{r`rA`ta`Ge|YzwV0qvF^@n$V_Tk-Mvg)sDQ2n>~xU=(Aqd)%}{s@5H{}1-~82bO_*FXR9Z~pN8U$KHG(BtPn<B!ne@BSBmd;!h=;OGDQn?L&bKU44}3e&DE<`^d^cQCmvQ@1c<!F(q)fw1&mgtcPU_v-rU&b8-H_`=toKV|C<ErGM*m<&$GlaskJyiL&QtL942yorLz`9h)2eZ|4R5By{>08G#iQ^npt2Gi_)uV5fo?Ci0umm6I&pJ2_zO)?j^_uRT!LEZt)#g5SE1(OO|C43DEJ6Ft2Dr%~+moK+@+6bNdd}}bN_b|lGl^1!&9X`Ge!kd6Uf~tHS^T$aTB;pa=46slUI2bVLvG)dDRir`85*L<sa|LV{7&YNC<7?ewljxcKZ6n~MNlSLCE65Q-1jlkmY&%vbbjuW@un8+RBeUivVh}fhpPMVdi<rA9)v<03VhV<sBo!t~GfzPrY+=xFh_#PxzYf8Bi*JL(eZy7>#<lQJha&q~y;?uFO`LB2L$PLNAq&>wJ0lwCf#6bU7v^J$m4|87ZLMV>GrCda-YTkAODBqP5SwA6<Txnc3xJP-2|nlsv$Kj*YpfzT&`2P|=hj{#o4sXNJyUP+7!4DFrsfz8P64gKl6h;w4<6Es3(AmNYnHI9Za?pX%kuah@Z-dn=waWcZp#!HZbmf$s`f(t#m>{GxTVp|$PJz;qqwP?TRVL=VsrsI+1xUAM19Q3BbEjm*7_`73lwZkHTVnRMmA#Jd1Br(^y+K)N9AL#0rVPs8i723Uw~2AS_=w^oVP-8;O$zD-Yv-pOsRlN&X{2h=;?4KVB3Ls(1P=THio$7%BV74Xc_FS-sC)CAy0t1Gn@*SgeDIgF}hB7^z(dX@ygcTlT~sSczB?K<=n@fH>YZPW(j8^0XY@HriH<fiajLa?k?q`*4Aw3*QXLfkI{k*=^og!9%GLZ>#jA}R5$?uy4KpNrM%F{CbXJg+1_>9yb$7WHLhk1&@ha)J_O_XI$t!TXH@Rv+3H@6ZPX;Ub5F7H@R<q-02>xccVwxKFFJ-$!Z`5Cem&0{D4lmhn!tpqj?)HuO)z|?I*a1(8J{)yBvM9fNO5f&jG*ZeCAOT>ve@dEJGkG#Hm#=9;x;m#i%jD=yQk}b+5;+0<n-L=mJ?G9#)9Iv5cBcgn%%20D5~Tsv!~aX<UL9e6lar$^!Jo3IO^X)ctSOB+=gS9%ycdWJ(TYms>a$gwGT1@;QMN2?4jjS=+p%oZrAAYXuE91%r6Yad3wi42kreT8xt9mf?|;X(+mh3ogJ9D0^8Nu0*8H5B=5i6$tIVJ%Y>RT({#>c8oIbq4$X!TJFwjn#_4?joPm&;AMQ@@LX`Dz_`?8?=%Ac~yJE0ot<s3qn;O~_E)G^jSfzSvWvRWYlp}8=abP4048ZudsS3M<+>9)<n2A?~X^G}TyumCyV~fV`j06`ii9%ypn4};r5536k;=nw>;imbi0dsp81_)tbWgs^=;|J!E10t8E!HyKKGo`*mm`j5Amn{lg*jn9zX);me>6k+=xJ<6tnJUD9&BrMb+1ag1@hq6Yi;EaS_?>$^56UN!T0%j=E$5;2;2lu>+3@SR+2qi7`kdJo0lIMDEnRu;Sc}{n#%XN>U%{M0K^+ya&F0kRGi&-&j6XmU3dId3MyGBx17847EH=o>v=Wl5*XT3#&7S*pIe-PmTrD4yWSx*D#JM>kehtZ<y}s6?P0$7&$AI=R|J6jHYkz`qCSoQ6BIA~h@pkGDnNpa|aa#-+LqXS~lPd%DX><3KJKcR@lyay1iuLlmPN(99lNDHv7739{y`FPP`Kfpg6E_9f@z6Abd&;+4V7gjOOk&?KYPmCNtZ28!*o?C$wZmx`#n|Huqn0bT{3Jg0A{(X%TpuJ9+^R2(7oQ;EJVgN!kTQUSEM`HR;kA<g@v*w=0DcTXKFu!`2dMb~cNd2{&<+c(FSi>GD4mjTDk%8q(F^Q`R<DUxkDYE(s-jk7<1&BEFni6dnhyUnNfG9y2{ON<b8j11V9P?UGap`}Eo^Cr+!ti-CwBUsD7bd8Wwh#tMk^CsKHPx_Z$wCCGE9#R9teuF!KnAZ^L`U~6Ff7loj^6$yu6uqy!92z*YTcFWx~XDdlfiKLt3&oOzx=~NN5^I9Eu>~urd$lN>y@trnHxq)M&66i;t?xbJz!Rkq^|pooe-y24(G_;*QbRsdqK2JeAY~>Y^fMQ|7*0*@0YZE_b%n)W>ULcM-ADy#IIl(QYe^CM!J66@Ge(oEuviH#W8A)~R$$*IuncqJFZn^yR|{BgQXD8rlTt`v8l44ti@M_J>e00seCr(*$^2scEl}lU^eAxCsO~s){JcUgkVY$b<~JZ0#FpB7B`j>Y{TyK)XOl3fhN$cZTcwX*AmqXquJOntcPdsYk!1{d&iU7c*1|XTrwN4(}F5y(%_3_uqoa=t~6n3BWIm#~Cwsb{{kKH1pZvz|Y{@wQmi@E-QvJ?j)ZHCpq1g;mdA<O}9YBo2xWe8#GskL&k1LW!=?Qw>w)kts~jyT>H*A+Hx>7=0EVK)~|nW0828*cEEK?yLY6Y_cc27A*RRp6q*Werey@U%loaoRVB#NN+YhEq^#zU@3p1T&h_u)XsQrj>I9?ccAlWQwpSf!=hfbrQ+D6jXIF#jhg(L^hPYcsFbZRp^JGRfG>g}4K0LJPXR35Rb+Liq;Nps83OtFNlaLW2vRsUw;<;z_xq`$$;D_S{4L)z?x@Z~ybFEU-a~)Gww^K>rt#<U3^|P^AT1}V4WpB8_c6Ses{yv8VzA-3xM{8$n4|S?m6=5{zl!J^@b~al*dJN8yR4pAQGF(UjQchDaHP-pG8sjc=-fv-|C}Y%)x;z6@hp_;WrXN9M-UpU1NlBYaNn1$Cy~qI|suBv&vtA%=HV5Q*;j;@0e^OY}s|yk!XAxXeQ@hU2C@`X9_;#)0Fhwu*S`#5YzvOnErtW|+00xW`BfHHsv;>5uC2tps3XqhP;Z(_>4`)1P;!I<1JyPUT&1eZXf@Ob!Wh81x-~c!fs<kQtYpeiny1VBLg?-w}P}Os8?oi!(_T&KqV|v{kfp<-2F3%dRwWMm}nP-iIc=Tu|i@ej|evwSJYtOca9>ooBc7=lhDH(T5I{=LN`oj#;G;2B0<>ZoWh2TPFflSG?U`O-W83bnV*l{?)ISD5NxwZrHCb-t*Tx$xh)tz2R_jQEY>l<xlKT`l1Y$l{d;F_HW|5$)$zdQJ=rvA;L@xX9p6}&IXQ+<B8-Q0Wj^y%ZLpTCT2*~L1pSpbG~oR{)!wm3@QfIr>9$=l#qBGYpR(PmsufBUz8Lq&JyA*8L968^Tpf2*NZl28<KKw$rP9m^8&<a<vDGww~~#LzL|soq4QVMtQC%vO+Of2=q{^qQG|W_ul+0mUf_a4-(wkxP};quuaT;EQOq6wnF}CvBh>M!dV1Y{%Q3FNO(oh75ywMOB&_3_h}G2WB)Jv)sHY+&tPD;~|vfcDoHil)ikk((Nlm#V|Xu)MBa_`Rr&1MGsCMAX!GB-Zn%M#ByUVt0<=f(rbgHQ9m-20=OoO+Ym<uF*H(hVJ`&xm+U-Z{n&VbOpmE>-`Xsjbo7fS`A8SAYO+Zpna*!#!w`3Ef9cLA4M240CNVn+d`FMm(OEcigLDo$ow=hygk{j<TR$*^*w59D=Cz%tJCrAF+o@Z7jH7p?R$?f%3+Xj_4n!Hd(Kw?P1e%-~xT@&jyD3wnW|j!;<TPZO&*hT&ct_iL`b@pgwmSgE<|cp{UEx{(<>s}W=jy$-xmnm0<^A`KYU+X7Tn=*Su7*FEfG-3K8?(jg^&edAUO!8^FW=NZG_uR&i@=vz;{M$eeu4$GV!hSd?;AJ;l;A^=Ax8E(<SC-ufewDgNwZ0s5(m$Wq*@0eU%6q!3AE3SA{IEmrUA`bK$L^~yh)YyT*Ztd_Xa;y5RLHAniek7O&Sdwa?cSDdWl_|Q?YB)Hn6acdth<hF|cjDVL*4TbWZnPeCDQ16AZX5#G%Qgh53T@L#?Bs*VyZ8m8!;bx#Dyn;(e^hq~97#_sJc)lvjlu6)&3cz3&y9)OZgTPcGv1F*m14aFf!hTMwmWo)oiZj~>~3V*8ixNB2Kt2beWvaGD0Cl^;TotrjCk$%vReOSiUc8Hs3|5z<TgrKFIZ`t)s-*2mg&mW*u5yAdle^Mh+3*AN_)45w`BSfug0V&K9{zoV&&1$n6i9xO-@2GellPDv|kLkVu2LA7DDI1A(MBn#DUmVF}=d?T57N48A8qor-Y{ng%)DZL{ZVu@X<bb|^Wg2i+y_V%*Pscf@W?wUQA>_K14OU+Hm^D?EyEgnK!X}*~EPQp2!?vSZ8xy$&Yu$hMvL9p^|wSeRyL-Mn*<as@W`x4J%wnbVjQ$GxPvE^t+LG>0Q6IO0@aeJy#EtYmC02tPexh=vVHZ!v*jbV>%C-zH2fo0^gJrl~H2*7!hw7}Nj?Wmkd<$IZ|Kv0E`1hhZPP~m{idc3ZWVNhxCF8If7gF(wGIO}xB$S>Una7$;4H>tlAF=7tD3<>gJ?IzTMCJ~A(Cm9z(d2zZwQ2kg;tb_|5VjJQIC&ZeR;MAA9F@XD-drnUHrYW>qY0FNeiab_MRB2tH$;s|ECO-2LT^hye;C+LAAbI@SpAY<*dnv_N6X)9Vts6E!s|`y5p3jL*b<msctrwM+{WL<+NPJ<PIrr3-n5PknIi4HE{@<O5?XisYpf`AJyw$lBCPV@66Q*b!^{}X)3fs}Lzt#*RSoP8xAO*Nhl>zCws)^2L9{)%W7?7r_HMCRk{ZZy%UG~dsnMs|r?~;mk8Xn{*-DVbCoU(BYc;Sa^nyhhI#p1SWyCM%~q(^94dE?17{p!ONEE9p_ruwRdtI%n%Ma}V3D-BfBv|CfovxR;40h4q)zR9D}X1X13Zq@3xA-31!D{%AKMRP3#^BFM$>HCbdypBI-EmS-aWrOkomsf87L5W3HZq+dt&+4-<oV$Bz>LO5Zr;aXf*nMp0t-ZV#R@jPjdZymj+U4yybxYjl-cI*@q>X!M6RxxzrXc|EAs4|S#&7rFj>fu--#-ybWzf>NsezQV&w-R|Bkr7?HfGzUOIf8xw)e@mN+C`<!0w$RjOY;dksH58Arhv!e##FT9kAwiv_*9YiyPjxKk{0Ud&^!s{4Zv}yfJ$|Ygtr(EE~!<`{?@vsy~s%;`JT^cyKC@v}45NTNVY4ai>{>SBx~<{5-O%<uD;oXPw$myR^%gUl=^2!jg|>{wRRCS50r7Dr{s`{fyPyGL*y3<IU5p=eYixM^JcTtlVaII?C4uy!-_5g_>@)JLx$EMD660Bg#($$rEU(S-1|&B>+XtEdPpqrye~EL$s(|zn$0xb)6w0Kl78O61nZB4T{HO*c*-naYT<FG|4XO@}>fQvngUUDVq6R7iLF}xC(+n@8~xU=G5u^FK}njQuR{ce`2=~%hCr^R<y{ghaNA?ZjdyL9-!V|iA;;_FZEDQ354w|kmt^fM)B6p7Y6>|l{LJfpVz{i96o-$D7(Y5ii@uN@fZ(|;lfd|igTB3(C{M?;-*)+hs<Y+bsQ%X@9@hQn4d2d^lGO5RW^gv4$7p>p&z_Pa)<N9oQf-N-1F<Q`JF?^f`{MD(}#9U__v4x7JfxDoV<(c$eGkKGE8mm)$#+cV!>7~qxz6$2ek!%TDS|1wwfK6<dK&t&9;?ARsaWM;|4OQjL_sY!WNN7B%F^#RxVo$_I;9Iddt3SQkFj_TeDc~lDCY9<gIRNxN``xvDo!iT0MG-T`Av4P&2FVu*Ga@4a4CMzgS6j3RQjJv<W-2fG8(;N?)9t#Z7JAE2Df9O@OuJ-^g8Vdf<;^TyaZxwu~NdV<VTn@$fpUH<ruQ<E_E+XI^+&s&JB7Dp6)eikGH7Bj{#irlrG)xK(qB{y;;`c6~pGHYp}w6!c`aCaUDz1q*{d3uyZBHvXxt@r2)BmFK@rBV$^0vUo*>^AB#w=IXPrAE4)+GP<}&lvB3ilZ5DjvVBN?{ZD*LrEs?XcSvlol<x?quJDw_=F{pPhq=-X0r4B-CoQuieq6Y@IcUAYTO!nf@otkV+&Tim_s1UD<(IejP|)x`Bw<%aZz4Ydg+Ye53_IS2jPN>27*)s;n2TUnd`xo@P4_gii!|M1axN>N3wo{b9vOkRNia#nVBdH{R9x)cbEByb6p0gW9#@Dtosw{J5%}zbYwV7LNE3kCSg>=du}%UM30N(>%gsN4l-9xkE;tszs%{j^8N;Bn3SE~Ua1kGmqT9p_;v0Y@K31{fS}Wdam`=gh^WFfBr?(ncP59*yHWl!l#+Vi*qbbhh_97qzlud%4XvvY0-8^Ci{NpGWK{|Hf^DzuA%zYesY<pJcAJ7n5(T^f;>Rr1*q5(wr8nhj9fQBSsmxyt63`)XF{4OH&!gdTZjU8ZN2*VV~mADjp#bg?$ck3m2r1&Rn*i`*VfgjS3*ocevW4u5vc}GDZ0ZPs0Q!kq>Vud-D$VF~|6(3y@9(hz~`4h5(aH8M^+C}6QzVIi?R^EkGGudaFiG3`SUqCi<7m$JLSa<$0&ws)d<Mc{8Uh4A*XLi0wk%tS7?1JAb;`e*a$}k+?BK?Q>rAuK`*j@N!5rZ<^;pgM5p8m9tCt1G)4YE!D@k8RoZ6ni#)~CO4!>{af;4pe&nc03inXpvgdgiNs8~|r9k}4^w<%;Us!{8dfF$QZRKFzCSN<|YNnZPUBS`gmgrvkOohe*@LeA-rNy*Y8fp0eD$$j;ulej+~VfFH*6#s;lbWBSj=6rjYXV{z;^mHXV1<;a-(BxvdvSw_anXj*JzLMi<|T(D0{xg`CTfDl1c$u7yh%^^jVsaMo&sBRHjW&MsDh5Pk&X#>{pazwsg-+d&@*LOz?P&Yv`z)u-LJFx)RrdYF{w*xRl_H|HG#n$=Sb#5h~Rr#Bq7Hi9E*BjnQsBL*wUK$V3f{g3kDQ<NL6Mz)RbSnTa==uBg&SelH>4MvW9ZBsW8?{2tM7|tNBC0-p{qAl<jK86i4WuP{%6KN7muf}r9SX&{p^=SLM`2Hvcp+&Kxr{=z2u!e2#QDK^q3$>C@7H0~<<W`UCm8HZ1WH2WUS3AtCEjl=+22nHlKD?zFubZ9xl_U4Kz#?*yWn>G_JTV_C2&iASd1@`a%kVc!M_RWU=(IUKfrYk@mP((7S&_OO)^LEUz%@IH>JS5rOG@jXC2m?+y}`Pky&s-3^Mj(_Pvh^d6k*#w3a!0geywvNBkqWw~W;PM@HuL+$9nEJBDVx4G{L2dt%%f0!~jh`VaE7nR26s*1ZUjYO4AVYuM`l')).decode(),globals())
CONTRACT_VERSION='2.0.0'
STATUS_ACTIVE='Active'
STATUS_ERROR='Error'
STATUS_RESOLVED='Resolved'
STATUS_VOID='Void'
_FINAL_STATUSES=STATUS_RESOLVED,STATUS_VOID
OUTCOME_CODE_PENDING=0
OUTCOME_CODE_VOID=2**128-1
MAX_ATTEMPT_KEY=200
MAX_EVIDENCE_URL=2048
MAX_VOID_REASON=500
@gl.storage.allow
@dataclass
class Attempt:attempt_key:str;evidence_url:str;source_url:str;outcome:str;status:str;analysis:str;evidence_text:str;recorded_at:str;caller:str
class OracleBase:
	contract_version:str;kind:str;prediction_market_id:str;title:str;description:str;potential_outcomes:DynArray[str];rules:DynArray[str];resolution_date:str;resolution_mode:str;no_event_outcome:str;owner:Address;creator:Address;resolve_policy:str;resolvers:DynArray[Address];grace_seconds:u64;allow_admin_void:bool;void_delay_seconds:u64;refund_after_seconds:u64;status:str;outcome:str;analysis:str;source_url:str;evidence_text:str;resolved_at:str;void_kind:str;void_reason:str;void_announced_at:str;void_executable_at:str;attempts:DynArray[Attempt];attempt_index:TreeMap[str,u32];admin_log:DynArray[str];_HOLD_NO_EVENT_BEFORE_DEADLINE=False
	def _init_common(self,kind:str,params:dict,owner)->None:
		v=_validate_common_params(params);_require(owner is not None and str(owner).strip()!='','owner is required.')
		try:owner_address=_as_address(owner)
		except Exception:_fail(ERROR_EXPECTED,'owner must be an address.')
		self.contract_version=CONTRACT_VERSION;self.kind=kind;self.prediction_market_id=v['prediction_market_id'];self.title=v['title'];self.description=v['description']
		for outcome in v['potential_outcomes']:self.potential_outcomes.append(outcome)
		for rule in v['rules']:self.rules.append(rule)
		self.resolution_date=v['resolution_date'];self.resolution_mode=v['resolution_mode'];self.no_event_outcome=v['no_event_outcome'];self.owner=owner_address;self.creator=gl.message.sender_address;self.resolve_policy=v['resolve_policy']
		for resolver in v['resolvers']:self.resolvers.append(resolver)
		self.grace_seconds=u64(v['grace_seconds']);self.allow_admin_void=v['allow_admin_void'];self.void_delay_seconds=u64(v['void_delay_seconds']);self.refund_after_seconds=u64(v['refund_after_seconds']);self.status=STATUS_ACTIVE;self.outcome='';self.analysis='';self.source_url='';self.evidence_text='';self.resolved_at='';self.void_kind='';self.void_reason='';self.void_announced_at='';self.void_executable_at=''
	def _resolve_evidence(self,evidence_url:str,attempt_key:str,now:datetime)->None:raise NotImplementedError()
	def _kind_dict(self)->dict:return{}
	def _resolution_at(self)->datetime:return _parse_when(self.resolution_date)
	def _is_resolver(self,sender)->bool:
		for resolver in self.resolvers:
			if resolver==sender:return True
		return False
	def _only_owner(self)->None:
		if gl.message.sender_address!=self.owner:_fail(ERROR_EXPECTED,'unauthorized')
	def _check_can_resolve(self,now:datetime)->None:
		sender=gl.message.sender_address
		if sender==self.owner:return
		policy=self.resolve_policy
		if policy==POLICY_ANYONE:return
		if policy in(POLICY_ALLOWLIST,POLICY_ANYONE_AFTER_GRACE)and self._is_resolver(sender):return
		if policy==POLICY_ANYONE_AFTER_GRACE:
			opens_at=self._resolution_at()+timedelta(seconds=int(self.grace_seconds))
			if now>=opens_at:return
		_fail(ERROR_EXPECTED,'unauthorized')
	def _require_not_final(self)->None:_require(self.status not in _FINAL_STATUSES,'Oracle is already final.')
	@gl.public.write
	def resolve(self,evidence_url:str='')->None:self._resolve_entry(evidence_url,'')
	@gl.public.write
	def resolve_with_attempt(self,evidence_url:str,attempt_key:str)->None:self._resolve_entry(evidence_url,attempt_key)
	def _resolve_entry(self,evidence_url,attempt_key)->None:
		evidence_url=str(evidence_url or'').strip();_require(len(evidence_url)<=MAX_EVIDENCE_URL,'evidence_url is too long.');now=_tx_now();self._check_can_resolve(now);key=self._normalize_attempt_key(attempt_key);existing=self.attempt_index.get(key)
		if existing is not None:
			if self.attempts[int(existing)].evidence_url==evidence_url:return
			_fail(ERROR_EXPECTED,'attempt_key already used for different evidence.')
		self._require_not_final()
		if self.resolution_mode==MODE_NOT_BEFORE_DATE and now<self._resolution_at():_fail(ERROR_EXPECTED,'Cannot resolve before the resolution date.')
		self._resolve_evidence(evidence_url,key,now)
	def _normalize_attempt_key(self,attempt_key)->str:
		key=str(attempt_key or'').strip()
		if not key:return f"auto:{len(self.attempts)+1}"
		_require(len(key)<=MAX_ATTEMPT_KEY,'attempt_key is too long.');_require(not key.startswith('auto:'),'attempt_key prefix auto: is reserved.');return key
	def _apply_verdict(self,result:dict,attempt_key:str,evidence_url:str,source_url:str,evidence_text:str,now:datetime)->None:
		outcomes=list(self.potential_outcomes);decided=_normalize_outcome((result or{}).get('outcome'),outcomes);analysis=dict(result or{})
		if self._HOLD_NO_EVENT_BEFORE_DEADLINE and self.resolution_mode==MODE_EVENT_BEFORE_DEADLINE and self.no_event_outcome and decided==self.no_event_outcome and now<self._resolution_at():analysis['held']='no_event_outcome before the deadline is held as UNDETERMINED';decided=OUTCOME_UNDETERMINED
		self.analysis=json.dumps(analysis,ensure_ascii=False);self.source_url=source_url;self.evidence_text=evidence_text
		if decided==OUTCOME_UNDETERMINED:self.outcome=OUTCOME_UNDETERMINED;self.status=STATUS_ACTIVE;attempt_status='undetermined'
		elif decided in outcomes:self.outcome=decided;self.status=STATUS_RESOLVED;self.resolved_at=_iso(now);attempt_status='resolved'
		else:self.outcome=OUTCOME_ERROR;self.status=STATUS_ERROR;attempt_status='error'
		self.attempt_index[attempt_key]=u32(len(self.attempts));self.attempts.append(Attempt(attempt_key=attempt_key,evidence_url=evidence_url,source_url=source_url,outcome=self.outcome,status=attempt_status,analysis=self.analysis,evidence_text=evidence_text,recorded_at=_iso(now),caller=gl.message.sender_address.as_hex))
	def _log_admin(self,action:str,reason:str,now:datetime)->None:self.admin_log.append(json.dumps({'action':action,'reason':reason,'at':_iso(now),'by':gl.message.sender_address.as_hex},ensure_ascii=False))
	@gl.public.write
	def announce_void(self,reason:str)->None:self._only_owner();_require(self.allow_admin_void,'Admin void is not enabled for this oracle.');self._require_not_final();_require(not self.void_announced_at,'A void is already announced.');text=str(reason or'').strip();_require(text,'A void reason is required.');_require(len(text)<=MAX_VOID_REASON,'The void reason is too long.');now=_tx_now();self.void_reason=text;self.void_announced_at=_iso(now);self.void_executable_at=_iso(now+timedelta(seconds=int(self.void_delay_seconds)));self._log_admin('void_announced',text,now)
	@gl.public.write
	def cancel_void(self)->None:self._only_owner();self._require_not_final();_require(self.void_announced_at,'No void is announced.');now=_tx_now();reason=self.void_reason;self.void_reason='';self.void_announced_at='';self.void_executable_at='';self._log_admin('void_cancelled',reason,now)
	@gl.public.write
	def execute_void(self)->None:self._only_owner();_require(self.allow_admin_void,'Admin void is not enabled for this oracle.');self._require_not_final();_require(self.void_announced_at,'No void is announced.');now=_tx_now();_require(now>=_parse_when(self.void_executable_at),'The void delay has not passed.');self._finalize_void('admin',self.void_reason,now);self._log_admin('void_executed',self.void_reason,now)
	@gl.public.write
	def expire(self)->None:_require(int(self.refund_after_seconds)>0,'This oracle has no refund window.');self._require_not_final();now=_tx_now();deadline=self._resolution_at()+timedelta(seconds=int(self.refund_after_seconds));_require(now>=deadline,'The refund window has not elapsed.');reason='No final outcome before the refund window elapsed.';self._finalize_void('expired',reason,now);self._log_admin('expired',reason,now)
	def _finalize_void(self,void_kind:str,reason:str,now:datetime)->None:self.status=STATUS_VOID;self.outcome=OUTCOME_UNDETERMINED;self.void_kind=void_kind;self.void_reason=reason;self.resolved_at=_iso(now)
	@gl.public.view
	def get_status(self)->str:return self.status
	@gl.public.view
	def get_outcome(self)->str:return self.outcome
	@gl.public.view
	def get_outcome_code(self)->int:
		if self.status==STATUS_VOID:return OUTCOME_CODE_VOID
		if self.status==STATUS_RESOLVED:
			outcomes=list(self.potential_outcomes)
			if self.outcome in outcomes:return outcomes.index(self.outcome)+1
		return OUTCOME_CODE_PENDING
	@gl.public.view
	def get_attempt_count(self)->int:return len(self.attempts)
	@gl.public.view
	def get_attempt(self,index:int)->dict:_require(0<=index<len(self.attempts),'attempt index out of range.');return self._attempt_dict(index)
	def _attempt_dict(self,index:int)->dict:a=self.attempts[index];return{'attempt_key':a.attempt_key,'evidence_url':a.evidence_url,'source_url':a.source_url,'outcome':a.outcome,'status':a.status,'analysis':a.analysis,'evidence_text':a.evidence_text,'recorded_at':a.recorded_at,'caller':a.caller}
	@gl.public.view
	def get_dict(self)->dict:data={'contract_version':self.contract_version,'kind':self.kind,'prediction_market_id':self.prediction_market_id,'title':self.title,'description':self.description,'potential_outcomes':list(self.potential_outcomes),'rules':list(self.rules),'data_source_domains':[],'resolution_urls':[],'resolution_date':self.resolution_date,'earliest_resolution_date':self.resolution_date,'resolution_mode':self.resolution_mode,'no_event_outcome':self.no_event_outcome,'owner':self.owner.as_hex,'creator':self.creator.as_hex,'resolve_policy':self.resolve_policy,'resolvers':[r.as_hex for r in self.resolvers],'grace_seconds':int(self.grace_seconds),'allow_admin_void':self.allow_admin_void,'void_delay_seconds':int(self.void_delay_seconds),'refund_after_seconds':int(self.refund_after_seconds),'status':self.status,'outcome':self.outcome,'outcome_code':self.get_outcome_code(),'analysis':self.analysis,'source_url':self.source_url,'evidence_text':self.evidence_text,'resolved_at':self.resolved_at,'void_kind':self.void_kind,'void_reason':self.void_reason,'void_announced_at':self.void_announced_at,'void_executable_at':self.void_executable_at,'admin_log':[json.loads(entry)for entry in self.admin_log],'attempt_count':len(self.attempts),'attempts':[self._attempt_dict(i)for i in range(len(self.attempts))]};data.update(self._kind_dict());return data
EVIDENCE_FIXED_URLS='fixed_urls'
EVIDENCE_DOMAIN_URL='domain_evidence_url'
MAX_SOURCE_URLS=10
MAX_DOMAINS=50
class IntelligentOracle(OracleBase,gl.contract.Contract):
	evidence_mode:str;data_source_domains:DynArray[str];resolution_urls:DynArray[str];_HOLD_NO_EVENT_BEFORE_DEADLINE=True
	def __init__(self,prediction_market_id:str,title:str,description:str,potential_outcomes:list[str],rules:list[str],data_source_domains:list[str]=[],resolution_urls:list[str]=[],resolution_date:str='',evidence_mode:str='',resolution_mode:str='not_before_date',no_event_outcome:str='',resolve_policy:str='owner',resolvers:list[str]=[],grace_seconds:int=0,allow_admin_void:bool=False,void_delay_seconds:int=0,refund_after_seconds:int=0,owner:str=''):
		self._init_common('web',{'prediction_market_id':prediction_market_id,'title':title,'description':description,'potential_outcomes':potential_outcomes,'rules':rules,'resolution_date':resolution_date,'resolution_mode':resolution_mode,'no_event_outcome':no_event_outcome,'resolve_policy':resolve_policy,'resolvers':resolvers,'grace_seconds':grace_seconds,'allow_admin_void':allow_admin_void,'void_delay_seconds':void_delay_seconds,'refund_after_seconds':refund_after_seconds},owner if str(owner or'').strip()else gl.message.sender_address);urls=[str(u).strip()for u in resolution_urls or[]if str(u).strip()];domains=[_normalize_domain(d)for d in data_source_domains or[]];domains=[d for d in domains if d];_require(not(urls and domains),'Cannot provide both resolution URLs and data source domains.');mode=str(evidence_mode or'')
		if not mode:mode=EVIDENCE_FIXED_URLS if urls else EVIDENCE_DOMAIN_URL
		_require(mode in(EVIDENCE_FIXED_URLS,EVIDENCE_DOMAIN_URL),'Unsupported evidence mode.')
		if mode==EVIDENCE_FIXED_URLS:_require(urls,'fixed_urls evidence mode requires resolution URLs.');_require(len(urls)<=MAX_SOURCE_URLS,'Too many resolution URLs.');_require(all(_is_http_url(u)for u in urls),'Resolution URLs must be http(s) URLs.')
		else:_require(domains,'domain_evidence_url evidence mode requires domains.');_require(len(domains)<=MAX_DOMAINS,'Too many data source domains.')
		if self.resolution_mode==MODE_EVENT_BEFORE_DEADLINE:_require(self.no_event_outcome,'event_before_deadline requires no_event_outcome.')
		self.evidence_mode=mode
		for url in urls:self.resolution_urls.append(url)
		for domain in domains:self.data_source_domains.append(domain)
	def _kind_dict(self)->dict:return{'evidence_mode':self.evidence_mode,'data_source_domains':list(self.data_source_domains),'resolution_urls':list(self.resolution_urls)}
	def _resolve_evidence(self,evidence_url:str,attempt_key:str,now:datetime)->None:
		if self.evidence_mode==EVIDENCE_FIXED_URLS:_require(not evidence_url,'This oracle uses fixed resolution URLs.');sources=list(self.resolution_urls)
		else:_require(evidence_url,'evidence_url is required.');_require(_is_http_url(evidence_url),'evidence_url must be an http(s) URL.');_require(_domain_allowed(evidence_url,list(self.data_source_domains)),'The evidence URL does not match an allowed domain.');sources=[evidence_url]
		market_json=_data_json({'title':self.title,'description':self.description,'potential_outcomes':list(self.potential_outcomes),'rules':list(self.rules),'resolution_date':self.resolution_date,'resolution_mode':self.resolution_mode});now_iso=_iso(now);outcomes=list(self.potential_outcomes);verdicts=[];failures=[]
		for source in sources:
			def evaluate_source()->dict:return _evaluate_web_source(source,market_json,now_iso,outcomes)
			try:verdict=gl.vm.run_nondet(evaluate_source,_outcome_validator(evaluate_source));verdicts.append({'source_url':source,'outcome':verdict['outcome'],'reasoning':verdict['reasoning']})
			except gl.vm.UserError as exc:
				if not _is_retryable_source_error(exc):raise
				failures.append({'source_url':source,'outcome':'unavailable','reasoning':_error_text(exc)})
		if not verdicts:
			if any(_error_text_of(f).startswith(ERROR_TRANSIENT)for f in failures):_fail(ERROR_TRANSIENT,'no source could be read')
			_fail(ERROR_EXTERNAL,'no source could be read')
		if len(sources)==1:result=dict(verdicts[0]);result['relevant_sources']=[verdicts[0]['source_url']]
		else:
			collected=verdicts+failures
			def evaluate_all_sources()->dict:return _evaluate_aggregate(collected,market_json,now_iso,outcomes)
			result=gl.vm.run_nondet(evaluate_all_sources,_outcome_validator(evaluate_all_sources))
		relevant=result.get('relevant_sources')or[v['source_url']for v in verdicts];self._apply_verdict(result,attempt_key,evidence_url,', '.join(str(s)for s in relevant),'',now)
del OracleBase
