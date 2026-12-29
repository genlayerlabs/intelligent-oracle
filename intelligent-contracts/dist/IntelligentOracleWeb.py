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
exec(zlib.decompress(base64.b85decode('c-p;u+j8T`a^SP{6*cnC0U<$bQr$gg1{5^LjTCini9MG?@-RRWlrT*K8~~JBtx?4JhusG|!hZ3KU-t(#9N|wnKj2^3%&aQhNOjM#y*tq(0(HsC%*tD3Rl&W!zPui}KV7+Y&vgu?FCT}>wkzs-?)8OvMs@r#tLt5x7dKt^q6d}Pb5?tHb`It6cSP?{KJ{m8H1mRaE%k1-g`Xtet*`2_7bHHro!9Rd_4kP%yKx-Fwb{-Sw0dSwqTTb3$^rOTJxcwLX$>A#eS6C^;Gtz1w|?rSX<RckW$LA#qFqFxuWoMzGZrL4n514f@oScrq|hz)(^VWYYkSKsb`+z%(AO^YwYRs#Q-YlZenB#V()iIE&;3ynt>TH#apvfnMwNn=0Aki*lsHWug7mId;jkLTo9gA1sN0wCd-mnIJ9>ZNxKMW9y}<b_zA0H7>T4+Uqim0^-5dA%2iF;i`Ws^tFs;;^lNv_x!kY)5{LwU8ctKdZ_vR}fr^GUlCG^UoSW#5KJr0&NwLXs?{J6$B8%8O!1UD6Bd&@B_2F0;oUwG-{uBQCC@9lpY;-AL;cYA}ueto#Bzj~!;mg>(zXl6TiX}V0H=*fECY1zgqo-e&P@oSFSG7Y;P`sqBH01C{mFTM1xo-F4<T2o#rYQHgrCZ;U;dnnm&4&|#(4eBvRTd6A?<I)@`4-XGe0aI%B-{`|k8cfa|&XbWhN0O&CKur_RqAKCSyUs>vnls3h;@0+n<n65)5Cd!qSp^utA`A^+B1wxMP6eKIWzWi_wimDb3{?(O$}KW;1cMU-Kvu?0oJ@ErPi0YXCwKnB2c&8W!ca8&Nfgx!r)(TW^O`B9Laj<pv`Qz@!mq{NgSL!PKTHE}E=vW6aCoRE*}$KK7=s$hPz;LVCFW}<FIr<HN}2@|zgjLcNhF4@YeK<FAln^mwT>im-X<iS!l+zagt!|Zi{f$JdTh`vV*BWqBnn5<V3HOUiyqgF8a69hHO@7QPZ?;2S)T>rw5B}4n*(n#e|;8$Z5zgZ6XnJ^G;9Ip=^4R*HYTfaP0?zDL9*L_9t?&<6=rxaXeyf7w{>T)IRqeJ@^sfglz~!jnxH}4@;^@eWy)Oo38Jt7S)l5&G9@mj1m_i6aYX`SPP~w85M61k>1we|c!lPN$tw0oUNQ*+gG5`c$NqBe0bJ#fa9%YUuO~{O_$Vv(6(O869}pR>!ZcnbDQGTQ>TFQtDi#P`D1q<K(_s~M{}#(Q;K>|B13PQ;U=aXJ%b<rApDY3k+~B|KLZ0axHk$h(aQG0Eoh+f**R5eub{_8h-(!!9c9{I|57>sgV8vf7(?<sEN7jHS;8Pkb{Q4}87C{otP>a)=l~epDpm?v*&>Ia!l@>Go6oj(~2|{AfT4wEem4PrnL0ugbO3lq^-AiOmt=xp@Oh1AddB_#2NH|0j!jsn}(wTdXDq=)$FOF5u=`75wpiu*Y1zax~dDCeOgXUZ}H!G{DnY?9&f|(O7VDN|{Gqv02mySESxa^HAw|#l-jvTY+8VXF@XzT-e{)lFYH*<f0h#_m}n$8(Ga6|F$!ER;EeQ!DsLZAEp%d_{r?&ZY@yWbd_#?oGfynS_f*0p~gUH*9CLRb+!gnq2ZLi6nG^2f984aA7#ujWCL=9L#eUm|8+_!uE7rQ(s<hS+1&xi;;r$;g|femuI3VG<<fKe!|6*9FXrm}pfDv=Vsj#lg1E&7bmE=$kk6e*OLoUfwqN3m^A7E9gNWX1r-M_*>U84#eY)YhPYCH%7Cu`}&)=y9aOJ2dYS7V*l4w5c{=B6ix#)j(JF&X=PTY^T63H1?*XeOav1jdq{g2dLZ_?kiu3rU`Z5%FeNXIqm?SqZL1oD;RxlKEx;DCvCq5^oM7tT`f+_n&0#hU4fD__kev4f#RpHxB6Qv%DCACN$N*3lHUo|U%J2wW>H^#zD6_XnYD;8>OV(>yhd8~aEMp%%1n^|E@Zt}CItr$WS~6;_cCkYmq;tR8qEl=!^^*w{Bg|^Mj6jzmm)i8VqbcV>0?fK)qI$|^fj^%n5Dw;D&_uf`=StVnHe!z4Nu!9(qwsdEb6a#q@uGpTuu~}1IC1E=3p7+=o*9yLYoQC0+aGQejWZ2(Rn<21%7uYp8yv$l`el=a@sf%0(%G;~l&KyW2byB0Kn)mOmOeyzOvSPxyx7l}yT%w(@IY#*ru2Z`1sI79ph~^L2tjX6xmq8Qh(a|0!pQTj4VwTHvyd($&{QG3<5;~67htZ!;8$=oMW8quAYIFX(T!0kD-5NT)^sEkWD^9xVEKFx!idEaFBHTS8F4OUAzsZtJN@T!`l;cD8Mj`X@pFt%%5@bPus{Zy1sT8~2ggCleR0w)G3jKA3o}j#u1#`LOh|t+^eiCC%!Vr}%5l*s05hZcinNtSKra}E<Ifob9u^lPljBWM@kZlb#h_?{yEm5<myzbns0@d@c!7jPG$j()Cg)zD=0YxnN+AJA9fa1)WfVg^%yO^{!PaSgQ5ZIiMm*LKf>&W3UvKD_M&B$*HhW>YRFIrYZ4GqB6O<tEFzKEDf(5XROIXljj-kq+dw;Zy=E3BV_)`oa3Vd;Lz7ztE4Scyr1P~ey+BM1p#h=r-Zl-av@dm9cX+&3Qgp5auS|Nd8uM?v`<V)CVq@#-~Rus&Wx(9X#)`7+F^%^7hzez^RxN<OlB6B8=VN^pgy+p=|deqSJ@KEqiY7@AEl9><#67(yh81x8UQ*<Z`6|DgrEf=k!wH5;A_+1fdYr*Flj-?UU5o-{Br*i&@IN<Oi2uJr31S}d~o^BL`QxSWu^(x2%w(z|WC->bZCSY?2^5@=TnG+kzIXg~sn%`y9Q5-uXbsa=T@69GuVt=*@r-FMWWH#2w=<sQCq^G+g=uz~xR*Ky8&ZbyJ(M{pQ6x~|0sfvEAt(i&vV%^Xvx~)~sg<h0@ML(&^nSQm-Mnyl}I0^c@7uccSJeLCGC?0vYvF|4%%<YXp2&T}QCzy*bns}LoeEnan%a#|V3{oWnuU7Job}4af3D=g5Qp=)x(Owvk3RLDL%t7;0&VxHy!fZp1o7<W%rNFbbG&qkJf#nHx43X^5H7Msxw>A=2&1)6&sX}n_d8=)nky*ICg&j;$kJ|^7_XHLdN;pYtt2EBuYZ^Vzg!~R!F*Te*nnTC1Y8y>{nP!pWgkW_7QjJMDh(4a4Rj%b_UoU0B{>o4kVzt2&q?;O76X#y?ffR9GTgDLt;v4e98VF77jXwB~iBVILTS!RT0Ct3+Hhx<7Kl+mq?=Qgs7ne~8ff&!{7z!p374;=i<q5GbL~Cbf=bA#uGE5FVvImbR?q~|w$<5^j&z-HMblYmnH8v!|%?gV)WyMK>T?2Ugd1UT9T-dV=7K+_d1{zIi430GlA$SEyl%6!D(U#>jN7_N7(NLdx3}Isokxu}MDrS_ipDpybAfpZsYjmq`4~@PUM0*S1vf$6@>j#bD5JeCqjkn|t9hQ%tiHWs6x^mhhjC|VNGuLP~_<wmZ1hppRW6H(7%TxE_#&}&Vw<+y)P;D)fI>o{(v*X^-h`fwIVvZa*x(w!iZLIVMgT`Qx4hG?1FdGbFHr)H|>;9kN35tfhzts*8e>*z*4VuBf;nOq3xWB!^`f{(DdUzz8y!smY9rhdh-<kVuZ-2Hn!Y;u35`;Y!1b~pfcz<rW*A=Yy_J`lszSjqX=~Gi{9z4@?9bX&xs($~Qc%@o(F!+-M=ib=n6>#OL*=*=dXx)6HH($fgH~M$lci-yYYR$%h4xM=O%PaTV>|I{p7_&I~<cGMb9xG#JvGFdm;GbhNtIMo&_~|k0CpKY|1+#D1Bw<rFZLn#RIT3TNm<vtZ9&>+UGuCFaUDjc@>^5O{EMUK|6L!izusK`6g7o}~h3r@M4)lUucUTN-wSXn;hTYgKnZVx*_z78Z$9lW0H(|Xg>p849W4&Kk?}YWvSZ@KIfb|mAdtkj!?4CWaAK8z)?2!!=wxfuBLshV(bN2JqF>pjlmYAy46{bLN;>SS*5r9&M7ff?`@T}ox+2azHhVZfvFAyoL67f8V<`~#ev&3Hn^1TJ`pZqw2M@&Lv@>Exv@RUAa*#SP?f#HYe*YG@xRxv!j!N=epOWz{E;3GVJL!j?z_&>t4AKc!h@cb=2hXDcpj^jQ7D+F&}!`n2P&pibBKd{P+{c!Hju(BrKV*v(tijujP+`;oJc>Z+-)(jWR7{Ki)JEBB3|Lb4=Q8p3~|N57IkR{XcJS+UCLSf$dpOJuY%7^>wU;Zb)F0$AE1+U{3z~GJl1zx=c5SD<0f|5TFNI&7hr1Cv>{y3R?3wZeo>6+8L>|yz@D{l_Z1~O^27z2#p7CZeN!bI?Y4-XK`LB%ABk%=Q>K0Lr5c*5TB2cBm5G@~b~=JmV*wSY)ap!Dzmir^DuSMmYgcMD8_*Bzt}B2b8w1)utPiDc3ciXa$9N^r{x!UG6{aVl}MYU<x|srmQ+tvqi7?McE$SJT<$vNnE9F)V2mO0WG{4b#V^LY+r5qfrnB>1YI|9wP-+>`voykKT_;CVa!*6Xj*R_?EoZmWkUq9&SK+Ewhf)fo{<u54~jcLGGguU{VUj+~}h&P5olI%@Z3KeimDU(SL>^9`5|uH=gkELl`}T{1KG-L&6_tQJ9KHaD-q(V{m~$^wj@|!4&c!p{2E@J=}Sz78*?v)ZuH(A|m?caNh_yYqFBV#s+pou*RV525lJXOxZKVC`540CN^tcDhBaV_<6VkyqI~IaUJWnAnGN=B&#r$m-{kt^n#$_5L=(yARI${kvxW}_mO4^#<lR+K~46v`pscsBQx8chGNakgKDh9cVZeyYIs{aF41F&nFq33w$?FF7`-_59&4)B%m~FuohWoFuB`^%3cMhupr9L2XO&5FHZdG{B#_~>9j~#?-ZQMesXKfXfvGA}a}9@cKyxVFv?U_7u`(DagxprUf?Z?(k3(>(ub%-w&U}d;_HFC7Ow!<XNgJSQ->QE&c>5NU?(Ll25IYgaP2Jo(7}ALG0IY_&XB>$7gtJFX4K{2JX+;s%u(hJWUkHfv5sU7f;ydUy)bNkW$J_$wO?raWY6_kU*9lu4C}fiEnt}uGHw*mkNI@W@0zo4Q!xr$<<w8IkR(KSE%YZh8$otM{kSufzdTX`0Ojsxru$VF2I@g3YU)bRKFWYl2%9+J0J4bIe=~?LGmOo{Mr@p^b)a+CZQX&Dlbs?su!H|o6Wa8nW!d2~9v!UNmkr4XC3pQ4cz}ognJSw8Q<q#>H0RUa=>@_o4aB_k+%PZ}!X3a}MI5*>JE&z^U9P48+{~wA)W93?rJ59EF)TFJ1^l|CeY&;&N0s<h0rP2dgs^g1}LB4PfymHto$_8rZ(^yG?U`0o=fnPIRU@AJTGoMM$98N?gh>ld(V}lr)9ipM>l%B;_zdpc>IBl!U=jDw~Jh_*xIPAWz18OgrG?8`k;z!O*F&Hh|KEbMl_txxwlc1<lrp&(HB+Yx3At+AIjFrEu<>CAA2?A(EgV16;_1Hq^YS2ghUZ81gexnXSCjk6VtxtXQTs39x0T1_^%KB)BG-Kvh21%aYHL^kbf6m85!BoJoNPyWIokpi49e3cnx_b~(?uzvC*9SRqg_VOaQ)ZTMn9U;(w{oG`7@}Ls=aZ!K9bN(<a}zwA;DxB`(fF4U9wI?Khgiy>gO}2Ywb~l`6s`_dU3jHdXJe_osgxscBXeLR1q6WPwyg@kgwl*6vs#GP8d-_<OR_;8p2WiWn~~t^B~ftJl}Ren`p~PwJ_FDJA)!(v4TRgrKvgIMm4V(M#V^oN03xTxp+m3RWYiBBg(Qf7)uYhFHd`)`Nvg^d24{YFo8Hl>AH;y@aVt!A4;xZFOD=FQNMMn9@Qf!GIU$)R6dc@hUz!iz0o9*|-!4#7K;Ip5VOxb5!a=lj=X+Bv_8v&mjtzVTcM1h9G{82|bj&Gh2Xl;&K@&>F4yn<V7cU?dz%z9Y+nD%3cJ-YhnQwX?w&Va7ICHgnkdHc{NQjeNLj4>mp8cWLSK43=e2#%K#0*UvmG1Zpf-@782#6#tUE|X{7?V+0EOFxo1fzzbMYm7}=F{fkDG$1b!YLKbp_S|9iIQ&Jk7gUNnygYLr+T{(lJaxg942mC(E-LR$9Tmz1b|$vDTp{RjAr2!6%`#eNzAx-DmJW{;{<zrWi$)rR*)uFeryAYAoZ}cg|O-?<J&K=aG9Zi2uK~kK~{?}$?@7K|M=KAbOAp?kdyg!%>{10Al>ERPPMaA=*#_v3r43Bn+guTdi5=KL$B9HuSe%^Y7J4V(YO?^8D_t|*VN&E(iGud+Mx3XI*+zN1okY9I&sUElE(lKePKsC<FO!xpV;Yd;^5Zlp3!NY8J%2l`EaLVc_WroCSiJE@P(i_y^3}ZBJYo}Kf_b4+9gzT%gdW-7kl5Keq9_H4N@j<+Z!NR8uF6fF#V)zprP41;!G?e&g#o(S!+m1&yDullo}4LvG}N}JSluCC;3!8I%qV$=uoy!>)sS&omNk?s-$EQP!A0;k<4ScY5=*_UhizFS&Y}l?qbEN6yv|E&vx7BG^y~aQ21pMxiofiX>4oly(<}(ZoS`xMC)>6>ARN^MvULFY-tl>>;oe5d(hhwYkycOrXYXbYMz3O*P7aUl%#jaJ?;WQj~ZeXWUot}C3HeAxoqtRXd+@ACkxTJA5eP0NCm8q^3yfW>zC0yhJ~hC&%D_W;G6o&kIJysHImf=O~SSCF-n(ri{gF*8{Gt-z-0_20{o2HSH|mHn7fCs$viCrI==Qh<aX;vqh?nP!!-|*uSJlYZ5;4vH^HY{VB*b9mg^WSSC>P^Zs%3ob*%1p_nKN)ip`DolX1T1;?kJ^z@O%@^|JvYNrCN%+mz$}xqdU$lyLxSdR(7EQxVN{j1c!Bf0Xxr1baH!imRY0n<eCDZEdt0{U<q^D%4kT!%6(OOwnE2n~q%bYJbW(dt#i><(1aip3%2q-7QxzH4>GZbfIYI7Vn83zO)(Urt~BWv4P<b;)-MnJc*o>&=DrGT*OcD+_#3@K;j>W!|@6Mr<+0-Eth|8RhoLCV<zf$rU|^&fu4zeJ~pM*bje(L!!4kvX9)DW92UgJVBlTtI2U`UQ?-UzMsrCy%_Zevx6@ZHAUM)bNLRRa0tmHrELW8$>iU?b4vnB|JBVQ|Jp>`G$n`Oo>ti9;&tlb%V@N2#fmVqb`QRv{BFYv#`J#Gd$KfSFKB+hhrgoq2dlQ>*!F8|VFy*-NUK5LQesStPOSVA>24KLQkZjmwQzalQt;DBLRDx8?L`0P$^>U74A<oGaBEJmz%$8Zg@l(FG=4Pm!gUiO%Amv^VYpj6ze|iQHXdN43H9gkH*^+sc&i0$%?2ml~H#+I)J`GxNnU;2%rCeZ?EO}W?AGHf9tWwA>b1SA4EbvanoCg9k_=;>io7~~f2}zABjUUfV%eYq>zFJp1ky2-JsWXMt>Fs{S+H{4X85+kzu6aH%8<*5V3@m_ab`kt*0iJ#j@K@Sbi1CaUhN~LA6H(r((zftEg2g!7$9z^H5^!>j<#l@Q!Aln}`6hC^-`R7JL>mG&6ips@*(8g~fBf73QABt0yjkm71xs6Cx#y_$G!lgz5cm~dN7)yi)b0zF!<>IXSzH62T5V(vhWeFjOeK8_rqF^bNISQCw1>b&Q0$+hb%IAO`&M7+MeoBvtnw-gMG-k<4b;+zPtQ{Dc)Od`IHe%NFeut+D48MVBa3$6o}ww`yj2lCDcva^KS&?<k3o&HmmfBUQ>E1=P$%L8K`O2&4z%NPWF(IctRn!yj7Tn6UgGB!)n#^eVT?JjlBkuywP9RG91_DNhgw)p!Xo;XPNKEWjThMTS`lGUm$Ecxe|S?|K>}87A`;nj^SBsCxL@}tZ#i=S(Xp2%boTP;88AMl1qiqok?b=IslA0a8G&$mAts8uF!Z@MxyJX5W)knovU%|KplHjod?weR*9Y3c+iz5Gn?@sxo@_2_g;b3b%x2)nfq4lrq(6L-qy1r?FkZh0eQM-abyr~^Gn~VxH~f46*q7ExzcVx@cQHAXQ<2@oDLm!rjly<0KS83|EKBD?RKYUMR$Cpp*}%o8LkGP|($&<Sc6U#--QDBoqH~e;T#cu(_kh>H;|U%K(xO#)gW+0iFkBkYqJ>JHv>XFkas9nM`u2D38@SpTL`{}ZY!o~SS0I+^YUkRq*3nLQgoUMAy`k~Uqd0Aam|oRnifW6JQ!?6;o=FDn<%>Ifr*^}ZD&8x^lVErq$1CWkt96Wa%X%q^@CHv$D@y&B2;{s&<W%gb*|&6S&y~Th#^)=$sa(xFWMN|$4a{rpkJ)KFIv~CQ^&q?l8pq(ZX}^~G=lEig#w7-#MCpX-EE00@rWX3Z#V`uz(ZrjxPTodgsB%zk7#%KYxB*71frs@#!2~}jbGw(?nWSQEpXp?CpkT^CLB{Z68zkESfroH4pNq|-eD@>Y4V2q5FJ==k?C>+YTM0r;>3YiNa5ma;3N~4^^kXl})yQqEUxo8Hmk7ctzN?myJSQZ77nVG6gmB;Cncl8(PI(tKGnxdw+;Xx|K>bUBG?iODML#y`jdE!Z*3@m7Ir87aGq|~bkY1rr`&GlrP~ajswLPKAWdQESv~!cv1(AYp;hSYtAh^Ou0^av>R5+kspVtjBYOf65i*Y}Ppyd@@bb3>im!1RCa=gczv~K8nNeRFL8S-N7E*^mH7{c}x^kNWJC#Uy|qF)KZD!AY|o-y9J7jsg9(^~IF08jF0l)dA-a?om{!+9sI+EwkHDqR5PV-EK*vsTpS$|zP>jB;vJ_Z+$o{K*dmfJW~()z+zTO1{3@+U?f9H{e$-_BiGH@0sYMex1IwqFZ?4G|Sf38JK?2R}%+}i#R(rKQs#h0nxyvt>{*L?mhZ(Mfk2_RM0dKj-1PIb4`SuNbumjQSSfKrPu|^6##m-E`+4NmvkWtFh3U=8W(*m8fJ7~tcOqSC<fW9NWuv~=I&Rn;@+#8=zQ(-ucd(JaaGOHu3<F*l5tX%rd;oN7;s`p4%%6y&ao`4YekSL|B3`?U%8GV)I5&CrCnlZe&kwy5g}V4a~)S41@~#`4M&1tq0e_b^LtIases>Zi-2pmT@229l4qCpxub}^lPBc|7n3{6^B*upZK--CQogi1h-Kw&`GyvSeJHEX3-iOaj?o9yhZ~XUP~6!^b_;~<Jo4p6PgC%K^H&D`;OTz6%vg+0I6DIT&O?6Ocaw*|3#L;%!GIH|h!numqf8;+s}qOfv&{@nDb{hEOuX(W16qF2N${(k+2NdmOj6}4=PU?6AiJaGYN?2LgnNh{(RTxZ4W1J;uU<;s@y|Ad6j{X!B;Lb$<SK6&Ii@!Ee*EN>n6S;$SeiPTBe{hL(>4T6Fu69-xg8##nNqQ=JpKYW80b1EpfZk=H!eC%?$x=UiN8FW3%bf3&L8O#cxKJynV5Xe60u#=F<#QQmaSn58^T_({Zi}nl`HJ3@cfvXZ^yVanQhH6Tpk#RnWW=TC|bvIpT#a5E2M+kFYT%!Eh(OK6eqiI+l7P6r=*R0y4IR$lKU{qX)sMt6fE7{Gx{K=PGLFb<CP$PD(A7!TSG*UyYZ^JA@xdr^a`_yx0qaV)O;)9_mGoCiC>j$Ud~@tO5ut^pWg*E`(_RQ!pL;SukFY~g{F}UAjY`7qRwRjv;5gtWbhj@bV5DB!>iCqlQn%d7^FiyUCZ#8O8L4drbGbU8edrKzHJ=wwZz8I6~upvU*BSwYV#&3UArt?G8uK=o7aw^xG+hN=^bVyLGgmA&kp%Lvm+FAyt={YmdisNq@b{D{75G-c^fvtle1A=XKP>v;i35M*D9VLY3vaBa7210E1(Omv6CY<@fJSAr4+$_@W&|3^bRq`Jn&-%3(I9vXXbp)qS+t}=-V)K*j0q{z^D}+SW0wQ%HToKS%lZl__rFeS{T5CbsvbA7blWp7<5rrw&h)O@tq50pP6Cu0FcDJ+6^~w@ObNd4r^ZjBk*|ssBzPPmz;?d{~q9jEn|~8Qt~(m83Scc@iuvZjdVzw3iv(lL70tQy6H}Ef%a+S({`iI@A?X>6vVMV_wT(h)c~S*57q`HKtmSLeJ30ptweN-pKyX+*p4vMXeW~p1`^qwxW98pdI;n_`e_j<e%qc%4Q3^I$nM*VJAqTY>n3HVhPDAXwOG#moLa;R*Fv#}(f~6)xnmL3#%f)ue(i1)&1!hpXBGRUj}eKojn{V6TwlqW(09G~T`9A0R|=$#y7TXj{TFUSWw+<>{(;Z9u=7cZeVk|%7yPsWzlvnm$I<i=`9H>watWJG*Y?s?0tW1WAC$2A`r9EMY5E$h`@Zs@9})?-jof}&U%rgbZx?dlFnVd4X`6=4Xvw~v$BLf^zy*wDMoK0$$|lywECYTH1?EP4MX;6|6;0fS#oJ^WEY$I<Mq1^YX<1`VwpE#L&Kz)CcwfvAIg|%4NX7kA{Dzl5HI!x}QU2S60*v^4D$ajpdS95b0viioFU#T*%g99;b0W4eQxxUrXhmPY@K|>3QK%rAWRK<7h^4BMc}2^H<`$vVx1YFEc;4QYK4AN)z~txc!&kC=`*5-Xa}%Z`{OSU<6BB@K$~D_XKLA7IA2KslY+bC~=3W9?RX;ywQCnWS?f4U6w&krp={&#+lGJ;1%pwXGfE>teD*!Lq`RDEKZ5Scz!pD*y$^0RWT4&cHuZ1oVO`pE~^t2<!-_h9)@)9FeJe<f&wX*e&gyG!L*iL4nuxD}?#V8G;h~35!dIVCe3~_!!QkeUl=jUyhb$NQVa9h;QRiL6o-tBGd-@;R^;(x!ONalY<!0=X8?9GLI1NU7t??T$~ny5ENBk;(6Sxs+|bLih7z<vl@;1m|)AjEl&aJN=qi{>%nE}5hF|5|RdFr_5CmCB+h=N-1&JO;@pkvzCy2Ac*6T}`gD_qn^yYAM)b+)&Cm;y)q1Riyqu3No+fA&Icx2{h~PfU+k%663)TNP4<6d{L&&Od2)x?qz_ArmFuJDejya')).decode(),globals())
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
