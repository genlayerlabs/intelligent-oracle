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
exec(zlib.decompress(base64.b85decode('c-p;u*>dB^cHp!071{FiO+bQJq-t$YP#XY2iW0Sy#OmczybO>8C3KMh8vvzJsTEPzF)<%t&x2=THhX65h#5b4US_ew;fQKqe@Okn{RN+s3pP?!b-heSwFu;L^5n_0XC|Dpvy-!d^WCXqcb$eod-AbQ*Bw#Ub<U2>4y)sjX<hfsJU(wb$6csQpVQh-=LpK-?|{8S`PiF~!Nm2aO5$E>GcS(aOHb7!*N;7NIjvmJDz9QMa-t}Vl*z^&w7MsEqTT(5$^m#-JxIJai2{$RzP@G}@KCpmOD}PgBvMR`j@`ti+Hn|o>iU{LA%5%!apDFePqDN(fo_qPETVu|>uYwtqZsXhzILIny}l-%V(cvN^Wy=OMz`*8>J8#>5sf^KGe_4n$}^}7AZ7(diIVunPp*^_h1D=xRWFxBT|ar%wNH+m!K>qj17%0;V_eVt8%^7=z6NDKbbWB<oI7XVIE{g*KQ~qZ(+a)$RD&>@xl{kGHyDRA*AJ9yce?O!Nh||N!d^)jQK|y&kv~_|$~3(3B85{n2oqunYErts)-Wsr#gSK;xyk5Cp}*?6+i&~$r@H;s*2TqkrN5~^dPFr#^`^iylZ~q+na5CcXWehqZDSEl=WY~xN<*!ihFuA~WEzeD1!7m`ZgN$L=TkpX=p(B3s(ol;%97uQlI>bwzUr(&CE{q)3gs9V)_~sJ+&~2^so8s?_fu{#IdwQq2JRH6JXQcTO+1ULm^1G(8KG%LAXBni(}gLouT5YwK&F6{fB`Iqp#el>+~NgefoFwoSt-|cqlK5E%3(^rMPd$MaE1U(E2SnbCcG4vGS9f9D{tljQVK;FRAWCeRo!4rhG95WOtBPdnRCKLG74v&61g|pJWRYG@!hE`6%@kZp`P&u{=|$hD4_(|AkSW6y*9F<B|;*nS+MYn`8?%BM$lzR$Y}{Adjnf7BZ-u^8Iq0MsGMB{yBolZ;&EAftdJ~5_Q4Nv7!1b#D9H;Jdt6p(*etKrIMpn^WFQ%4W#R{8h2Fti1KuM3dM_B;HjM2W@=ascumzaAdjtd07%zqj)s%~ic(ZqZanbLqu)-G?HL96CTW@UD`Tzt}p6(ckGR)K+$EXn3yf-6no)Cxq_+gNPEKqewaV8F*39c)&;(`RqoY6v(L3CwfjTf_d%qui6h!>GJaO08h8;rHpO61L_F2JR`4Ch6)`glZh#d~S7M+I|EJV0cy2$E<KCm^|~snbD`s#qXop#Z)&P5Ncny-O_PfJakc4eYE<{h1FiErUJO`C>7!Kn?!8%;c%OVWX)R0EKr!*qJ6Yd%D%n^Ulqc_c{7FuZNi({s!A{6HL9?Jh>%6ek2XB0zM`F%&SbIaOTJ11f@7ptZc@=gc)yDt9rFcRjDzPw|+1QaY8s5)Rt*`US%N6w@_CBfl@OyT5)4pqZFI4c_wc_jof4cm7h3x6T*^LB+{vQ4ohsr-X0vQlFc)>vSN-JOjy8m<AFOKM=)qcb#t|_nwrU5rYM-%qy-G_QKYJN{ph6O431B_1IuZioH>Jr*>wyG3pW^gfSxyCtHhf*-+;%EHgwEJ2MoADy=%~0X>-pVPyN8-_Wz{ws@py}9$@!#W7SyN!;sfcPdaV;`@zY##}2p^;Z5L0R2G_@&dIl(_Br^7%wA3XILRuHzdu3D+~77uR0_odvkAV(pmk>2X_J9FNxW!q8Nnh*%)fC4tX~^2&tsyMG0+O&wFd`VKQh0|e4%Gg*!$V54!k_A@)thtSz6EqN6dIqt@5{a!`Kmz=Z<}H+&DLC)y>Dxo^I|ufgh-1920pzF8s(-Mqx1aQ8{KVaVnK*oz5L+r{J)s9a0vIJ?tU%Vc-JW>w*jG>3{`R^n-+1X&kLkfo5CPzzs(z_hbgTkPJQI24Dme@6wAZ8)^o#x@(xbMsCVkPY`^tlq5vs9e_Y?q>2mxrEW9e=pzpgz@*N=?13=5vsjrUF&w77<`wYM6*`YRv=Bg(!OV?bd&$5bQ?;Pf>dkzI#80MPxkW4AV(i5uC`Op&cIgBif>dg<zb%a(`7sddl8EXtnfTsx9D_TUbwL&FsGKV8hPD!Oq)rlsWEuvSOP!mdGqM*O7z<muLXA%j?RIVsWtbg9l5WX$!Rhw;D_NtXp{%Ofie4Er5Nv~Em`1Otvd~{L(O>HHi<2_dJ!40sW&*PTrAv~VF!QNMI)oc}DRGwwV+tBbDb;8f<~su=u>w?~Hz*<Kt<lrv5!s|r3}9l+@+}P;0})e~E}fvMf_ulYdKfOiTm=4)U}*9{aWp_$NuAM^UMR^8r4?d2#uQ8^2zo*Id=1Qq#UnQmlgSg}Nb*9on0|EmkL2>RhAURwdT_;$&_5~Gm3Y7c9;oGb0G%8h2RZk_MYqJFGgX{hafaa1BIntJ$xn)&1(Pz<;qrpApH~V%%y7D3(#k!c2Nc8p$CLqgi}Rkz{wl9{rE)K0kXOO&^AqNmG0B%+84h>+z!YZTm`#DKGVZzA9Lqqc;1U4WfonaVhY|S0Bm+wjY=y-axnYBFz<mwDcqP*DctbxidS;HZ$phh1j&n}5CD18Nkb}U&Bv;-88o)MAAfU$_LzzI=-e4Y1{n0I>Pu_*d(WQ~mCFgLgpvyHPfY5Nzwox1?`k2JEQ;Cy}S4dq!BHB_Sq(73E3JC;z9T>en4`I)69&L<RkueV{F6bSI1M}|d8G7!&6OR^g<zT#6=1dxfQFg`j!ZZ%ly{eYEhk|}mn!pqk)Pxw2K|eL}PLH59^A2Sp)v7?zV$l*>OD<rB-zh_F$@yHuu`mMJBUOgqp<I79IiT>&4+hsEI4l|uPggR+q42$ydgb^5TX=4Oi~DjF5wJNp`BV3{NQo8YoE(SQoL{EPksmvq>N1FQzUQk@iM+`o7z^qZkXczHy~DfJo}TUqr-$lIt>C%otyR7X)lFf;sBSIkRI2Z5OKMU-URE?zx3#jm(DVFH^@B2>>8HzNr265?MbKY9Ko0%<zThB-(ZIcoJTD$#Zf^igFoxDV!JL25#LFb$@qfN94KE5Aq*4Z6E#)2ULgLyIrY#*sNxgc}UMP?fRN}^@f$FE22XCYavlTgRu4_J(0#9RUFdh#A%M$A7BH15nP|TOEt(;srua(cI3dYISO<BDnlVE)fJD8##w+~p}6G)UR;Zs_Q(l~j~*yvd%<TH51)Nl#e8a50|S*h}ia~3&Ha8^ga)tHn6@8j-X<x*a>^^zCtFAPc<sSTbWUDddpICtaMOc1BaJPN@PUy&EqfN3Ik@Y=hL4Mjz2;Y6ASkRt%G@sf)7#v2WIe+dStI1dAG#CSf(pqN0U>O-u`6Jnq6);gUdjWT2jCWmgxjmr~vYzfH0`N=WQoh_wwn`+%LRwTmB5{Xu2#hCy*2GI87$XvM?*pn0%vfW(@8dYfohBXYpc?C!;J!wj%Ez8*&X*<<wRlVmvgpEE#wgAYgm{G=lwvgi-k2bhlqgy?@Z}h|<+EW0RI)9CxzEkb@kp+R%cuU@}L9)?PHnG+Rr;X+SJ)dT~;~2Fn|1T>Br`BZom|}7F<j^@jHy)SEZI<@hDYuqMoqXY`*>cX=h`fw}#2h(LbnZ_*Wk`D$7uAc4<l-W@xR_jAM5Mp<)0e$p!4nkqH-A!gcYoU3`w5!Czy94l__#kk!unz_Mcv(#O&)y-{dRlR?XS%3rn@~^8etRQeG0;s3Jk!IK7Ms%IcFuTx3>FVD_`pu7vsB{R@=E}&lP;F;;Z`gPvVu;suvf(l;E6m+dKuT+|_DTy#}poPxRVj_<5#(rG526f1%Z?J34gY%}-99GqZbgc5Y0f@U0hMR6V3aVv*q{vEX0BCRUqRNAS}n)^}t?Ml)iclTl2@WLzcV8fk>2aY`I$;&h4g9hs0OnQW34xg?h{xgtLKfgF%S@|sM^3<A=lQxcFL$xDz6a@Had#A-f?$vHW<Nj!qT$M6%7_=<ElNq0oLW72Jq?u2xIAl(Df?U3#aECK1pq<cfUZ^<>eA>Wd3H_0uzpk#xJeM41{q}BQUbRQ@}<2j}(bxJ5WCtl=--~rGIykMHkg=Y;n%Wmfo8p6vqynv^$h{f|LoT6jHn#JDCm+y6Wf9pjdJYo_WlczeZ!BcXBWjpwE1&SY@AH(w`Ttx8r1RwotEPaXq{WtLRjDfyp!#{^-&%eA%;Q0kS2R;M*6~}!9S_t00gtu`xow^9}UtyISdBN11V5K78BLN0?isGpoU%~Suc>Zw#+6;qbbl^7VhA5HEKfL>QvXOxJ;oTq0lJRhw7XF7^Vb=LS;sk;*AMV4uKf>2p`ucC-b+`Z+yz!sHt2={<#bBVI<QEL27jtKlevO^qjHd1kUcSJ2P1(9^Vfl{>cM8u25@|6T0u28WJN+KQMDV{458%u}#VCxBhyzA^cz{3fguUSpJWcRv!k$<)ujdU|3-AO5O7H(1!N*9h_%*z5=7<2V8#q7kK*3WMbn0a#l1P0h0%sU!f?HPL9)KH+ONpCRWABo4&HKNkLR!ze=5fP3YZ!NrzY^>7)ibdyJJlDQuJ`Mp%OQwNw87{K?40Tcic))4(>C7!$@@Qj|6f1+`d`2Q?|=V?@BjS$f5WwV|35#x`+pza{nc;(;@7|Zi$B;<HKq3axrPh&;oX1v@a|9E{~wBFFLpHg{(r+leR%ipKfL=-u)Od8`op_F`|$2BS@l;nsQz1g+}U}m(Vzbfe*{49{|9?~4E=xe>!1JlH-Gs4uUNqo=<)NP@ki+KcmIn&zJO+b@bmxu%^&^zpDFkfg=tq7bBq&|JDA*-sau$_V7?QYKv;S&!dfxwdv$$v=i2ipeBo=)pR#p_mcUtYOa`ap$;n(9-X`euRdc0h-bBIVe4$Y1zT#lu2Yxab04C^%sbcRRgK74@S1^z(cJ^4-%Z)CXPq1d<CYg)ddv4vVAn$<YVn=B7f=LCf621n7oh#-h6*bk^%a_|cZG_H!zBQQCdl=&8%8NYX4j*3!;Z49FK~=tv`Qs!E67dLb23V*F91NKB*n5MnD$*cki3>}+xdOHejGAzn@wINTN%YMAwh?gBq$Ru6732sZf@8TOwjHYzx@C${*n}0Eky&#SF^HSM&&?I!Ma<ol>R7i1F$F_Rk_r>0nWrEQwlHWo#M;NUUx(nm#kWD?zG15b<63yALy`TgUag<oCQdj1p;$AskOk}Toe>T6Kyaz-7v^J$m4|87ZLMV>GrCda-YTkAODBqP5SwA6<Txnc3xJP-2|nlsv$Kj*YpfzT&`2P|=eEB@HhaskdZymsF&ZWUP0cYHoB~>dCG*yVA3UTN7nC8l)+}LH-G1H&m*w$2;KzwC(Zjw?-IggZ+>B}hRPBZOi=C%WaZ96_ksCZyMsZU&w|4q$#OMNavbkmKi29h5M=T9Cto2#E7AV-7YVa4rjcmlc^TfPo=+)QokIKhf1L!sOGy-`5zW}4KwH6c-Id6sHz}vMPy<3tIm{I|koH4^1(9_{ez_tVNpatgvZ47bEl~HB9&@$Lty~%mPLY@G1XE+ru2~8e0VsxGE=;!&&;+3tvC#&Qv@bEwd%ejv|Z%)<p%o5H-0&*&XO$&n|6?;g;-CfE>ZC|sYU!O_{Jw^*Mq<dh?dW=0vth?4=Q{e;v=vr&5mhwU)o6u^0Wqa3Y^FoNj)wr55K*KQh^&uG7*ZHC$J)?3T&sO(pY@;T*oqLLnhtE_%0NAilx+6<<e9<w462^g7_Un1xK<T_2(gY?<b(}WPYl7iB)mapO&-kptCy_E@LyGIZ!3dfjQDVy}EsL#wxr6%+Y}0BwEp8*@xyUr0vwOM@s6C+4L{86*ZaFc<U@Rzp3o#$>t=YXAgQ7~FGJATBN#3IrL2))|NPkbsf}{Q&geO!3$89)v$xP>B&_ns2p=zu>Q~Mwj0KTtQ#vWQOg-%_d;dYHKkG9KJ%>2S&oTs;qbkN?fvN4e{DJT{RFwKCl(b<8SE3jSdEpXU3Me_d3oosTsxJ;-iGfn4ArlE@)<<M*hu>;#JVVutQ&lw1r`Qh#aFGN`nhd&JPhz`m*xGM%b)+&uyy{Vy1;o@LbgjK4yR+ieUN;&d25(h@2zyOSIo2sx&$j!(yi<x*;n3iZh#2d`QGqz~_&PZ_ak|;Emg-Ht1^3aRiE)L8C9B!JQ8ZftqVSo?@Rt9o|Gk#zmIUsUr8th2%I#cR9gt;V$f7zn2g{{>cm?jfdo{s5w!DVvA&Qu`=Y(7qj$j)w6if6$DUR=Zw!tdPUc~Cx))Dj8`ZaELF2k(I5&xT*m%_fJw)91{#2+)NCZ|TZ&$6DmxFizVy@D<D{6x2}x+iXtzd}d95itz_XLZP_9#OTzGX5b6piNyw4nN~t_^%{MqzS(oXE(fr{n5*SulB^T5gg7@R#IGUQv)9*pv<ce4;~3CB=D(UKbo-xRoQar;fXKL|ZM>cOL#7mFbKDjK#!%3;Xy?j6ecIeT<xY2B7^U1Pzhb>SuhXu0;ba9?qeVjGQm^M+Qhq9)!^BNNc04rA;GXjB7MQM96O%YFj9TuD8Y|kZF*f7uN$qeNMltsI!l>oSEkB7*y~u_s0@nu#1-I%8<HaXPI8RYP1f&e$Ad6WLXLzmTe|)U&I)EQTkWceV#Q|zQz}>~+4z*6f_2qWM0i{#&O$7xXJ$ixN(CRhO>ao*JN>$WqY+UBA8D_7!Rny^rCMm+aG(qNfbna~f3v5~Fb>_oMw1q9L!+k;KeqyKJiGpi~TSlwiF<P16^5G6ecq2k8lVN&n@IX+U4Mx2Op7)!`o8XyY?F6d1=H<<_<E^hyzK-{dDibEI+pEA?8q$)zVRBE^Ktj_vq9cNcPGug>m8#_QOldDIsnK9D79UlW=dcguA|I-IJJsqZ4a(YK#T}!sQ}1e4c`B&~)I~+irp$f0vIDu+T<&bCsgKvh?jmBPdH?V9quo{-O;&iCEBy2nIXAX4Zft7JtyAfiuDx1?MEzuC>C1-^MvPyQG_(oO_W>699Q4*i><^)00{rJLrU~%4Qqx``C%r`KaT5q~R25N>z07%*kO>)b+1fYIMEE+5)J5lZfOdh96toZh?hM!U(`fEPplMc8YxWJ;rXKy4_UmmUUd&J>oCzC4+q_#C^{UwD+<yxuqc0KQCjh@N9%szl-hIr})68dw13!ar*S<9ryQ~<_xRZP)oaA&{hA+DbHr)ahZ?4i@`=Ghn95Qx0D(kL&b-TS))7p}4&b9B1qb&zRWBvnwYW@262CyV^YzJJY?DvlJ^S(xhKE(7GpF&gN&9saFcX_{+x2gnrT4}_Ula$pQ^1Ze++PVIn98DGCOPyd8-Odv<*Y>Id?Y!C>bIKkV2kdH4y|ZQXY>2yM1fwukIZtL(L$i3z=EFmqex^zfQWqNt4lb@profZPISCmdBFn|-DV}>)pDRfG1AaJO(BSiCu8WrOKi4WXJ=Za1bvu;=-fBlrSw9<_rPXvvT=s?=Y<KtI=pS%c;2VR2ceMSC?V(Q9sv?Z$oN}0P%Fbr1M~}fdlB%W6M1~6~K+0(frpDTzR%6^{&igG)6lILsR+ndB>M#}{()1&U%=^IdB`MkGQnD|k<X+?e5LF2U=vgn2Hk$)-yztotg+D2*>D2`Zkh2J`si|FOXA~IGF?_pLahRf)daa2NpI>sjPE&V47ytvtiILrA8d?Iv(vr6eMFmJo%5bV=(1$Y~GjXOdw;n0-sb;i<8^N-_z%mlGBX9s52-R8@fi+eDH{IQHhQdDk%23sFZthUsd-mi30%LmJ9f5aEW-iYft+k|T<C$lTgLw34CyTt(;C_)zwrkI}haSZZZ+3-)0Vx@GOFION`TD~Q(ll#1(dFclZH3@MW`Rt}v|vZ`*%<_8@Yr!U!8r*h1G%;h@+P>}<XmeCuGO7hN%ysd+Upzp%0Z?8GT2N=i@-HI5B{+L&wh9CS55t!j`6^7WfgoN%2R#b*>3JVd;0Y8)6ZYVwd`UY*DL@-I?hXZHd`DeaKN8#;N)#^ERpHCgJ?4@r@#H%zoDW#^AOV3N(p~k;J?*SD@iB{IUulqypCmwc=Ej`gc<iHa$@Kh@KkRi(J&+_U1lptvOiWFA$rYBKeN3K&Vb?+1vnUo@W`dg>d|iaD)2=#S_)`|hm$r?3nSj$OSa?f&KJXkIYWlQyrL>i4F(@sv;#95j#+MA6>c7FkMR&na=X0`LX^IIv(oJ=M8z;WvD9L!82RjIheZ!g9w1pppuTU2B#7n4URF^~2c*{qNuz#bC<Sm$7`Gvg3Swxa=E7bG_Al9a#QL%E0GS?B;lAy&Y|_y$p5!B4z^ch6iDWvzoee|Wwf&_#pELl`p_|0)B=8+Qaz|(3%ni~x=yc|e1`(D)k8l0J3}Qc5JDS&ap6*bdwB1kL+G8BOEwvIuX}^$Oqvt@Bu^WvuYC)jMnSrZ{HoluOHEL#w&~{EkrukehnU8n0ou|*#`)s=dU~Fyzn9&uU^<QpY+j*|uYnz*eO;O(ez^JAksLkadm+or#lL`1ju&^;(tX}`Y)$aAPr2Fzs{f?1cCSL@;%o6wSp70YapcU(_-a+5MDWC**M1~mItHV=7xdR>ijFV=QG$jt68A-JcM80yvh7;(39Yri~eoX_KwSXvx_j!{l>$!><NA3-Ns302Qp*1aB6gO#3#U>4^p19sHpq^`$)4dm;x$EM9g|-F1J4_syvj?7NTkB~18oGu&oQG1aQq_3gR-6Px9FG;5;9Fy<J?X2ad?{q6c&Uu<bFbKt#yhWgN)fM$xjC(Y8<Nes^-v1tNikFQ=#jlAwtD&AbN@4Tds#yU$1y0a{1Ad1wHRee2E*)Gy0vA?s6*q6o?gf=C4lVIe{Z8?KGvSI#G@ncL9D>c53Ye+LvTtmoU*B7k;X$xaMz`e!7K_c$V(;gU_pW~n1&;FN?KVPN^p}5stu#X*%fypSy*<n><5|P2gxKmvS8{7Ep7Q7toDRV=?TejO6*9bn^Eu(ET&VjkC$ykWgD|{hwQ<`4*FGIYFbKOmMN`k@xa+iQ^h=W63+1?hfJHv9mOAoee6gC6_5|LfMkau`B_-<93H}biHFzQA_bPI8V0@Cax|l$W(!dWE4R8--#04NVrh2*fMM;Jiz1AllbJwi_<C&XuwNPqtRSE5na~SG0M47F1$G5*LgmaS-?wB1f+~C@p#52f3I}x7<8^%uc}jzKBiveJ(6S27I^8kyOSb{svcJWf)L#m7m;*3Ff;?Eei6{MAhEQZV$+!s0i_`sq>c?VYC0y{p+7Lf3A=ab>r@q{c0X)cDadN^pNTJnAyLBQ}<gs$1N=pJwPIk93$(fhv(kNCN?-m>Y$>Z1leBjUAODVpZIK!TA-LUz&Y*-5La!zcjgWhy+y{NS8rxA)q;tNa6xu>?oJdIGy@!Tl(|L#O=g=MS<y}?7{t<I$|AqseRFh%32heiEV*p8Ncvt}5<s+ZOPDZuTg3_j0QO>{o<_y>8wfH<nw&`u%LfHgTNuVW^0(vC|C+G!Y&qw+qp)Z#RaW55ePOw(kI%jy-kSNALO5Jq}brj<9G{PyqaLli9Ifa9jRs)Z}iZm<Q-@lq=dNYnIMQ_i!6eGdSWblbhjqt0f!?QU+>>b4=a(c>#{=h=mFEd<jUF#_oajI6wlKW8meJo#jU;sMuIZt_8iMOJRfF;~v&vv8Zcb!mzsP;f_%E^o|zY=>=sdC#k`<>vHEy|3+;x82k&acg@!-QSV+?V-)K(sG!F0KkV_1dABI(Sth|>oQLNM97puOXH&kQqn#LQnC%Vb9SnjZHq2tj~dw?C*Kl<c<2zjw~sJ#L)b@d{2B#FnC1E@KTveYn%~hD)gk<Cc-Q{OYenuYdu{W-nCbGy?D?!^QT?%ODBtX(?+>Z|L>7zJdkEC)9qmXvMohkC(asomlr?z8h;pBwJ65$ECIsrNQyXfRb`$dpgJ)4#lF`g>`I~#y^meJjMpo6&SiLPn>1-Zvo^CzI_1`>#!V_cVcDmD6zBb_HCx|1|bW7by&m$meC!ZWqega6IG(*k8^<OU0Ct_pySL`qK=vf$|HRZbP#4f1n3<>!;pEPC2?KW*tJO;zwa3qK(di+31b}5%P74Vx)5sOLD%<rx+8*;=|5Da=pzi}{kPVaw#JAjs|mje6~yM<VmK8&)WMP5Dhcwu%^q+#>`_5Mm^T5KPwhk8mNY-a&GcVsk*w{yNQ@CUD^;Z6L!7Utye@gqgqU6oZ_bmfo7ct8vnj*3;ByKEzdAB7M%y3)O3K2xmYIGK1?U&gxp9I2pJGxe>q8KgE)CTBW+@EXY-&KGkkuC{Tnugm6l4&e$OayL&O+8N>B912+I70qz+F0LbIQp?CNwYf*j54MU0TfL0xLz*4b7W`@9ZZq0xb}W)dU8XeIRu)wO9E^b*$e=Phlh*}XL>`6sSXAY*wP4>N38uH~3npdxbFwvy#cp`Zcu3yrwuU=|5EqNxZKc(tr`VP94Fff^`VL#nrq(bV?(B<|WT#D$wf3dCw{xeq*)5}o4lUqZ5<I3a4$k7PHV2n2NfT{@wdC~3ZEkw#k7Hy7OLw-69<XU6m%j1vKC3sD>)7M1!6nFC^Rl?%>}htg6}ML|(Y80#Y^U~frjtf~Ulep+MqgEO;ev%Tp9M7i;2Qrt)_B72oXRuXrjaoqI!wHx!g&EVQPWSL;Rn#z^{N<eUO*>J*7V55MbgKsAp}nW7Qb~MzIswP1^+vwC0KHHgcDYH!eR4ib&tbb=}3S8jq&4?S-L$g+_4<AUg3QX>cDun$rWz$fav;TkL>bm)_W)_cyp1kOP)88pMc1d;Vr|Cw;?0EI1)w`vIOQL*cG3>Ttw47jqD;N_n4&03h07<XS_#7;4czPu`t*--Vnusy?bsn^?@RB;?3g<F{e`!PA&qUeHxA3Mi4<hkb1#Rl*T#<kat0a;jL@_siL$N25`YO00woVSk4#*omJ?%{M3s0%oE)vW)R;1B=K2^6&FzP{=sw#-kSFYXgs~uxN^a7e6Xp2_cO)>CK*j}Cbt&>A)qc2{Fq9PjO>mOE8w3oxd_s+3m<x6aAEG_&|@2^I{(y#&})7ac~kG&4H69?y4RqukOMR%0lV&tqobY)FYyb8&<oo!%rth?gdq%5Bv<14>J^h@nBJ|I<dNbZn_*M+Ck1{;KQ|+;#E<c+x8xlKwF^*cHlKRgY!NHWkVGzW1FZPyityN>Ldzd}9fT7FuevTGukbBCQMU5ds+vhW(?{&Hmi(%)nY$_sT*tce&u;z`E(52R$MO1|M>w<dMT$IJXk-`svJk(CYgUHg_!j9u#BWjxtH5rpCyN+V;0`~@X7%)^eLQpeC1{Xs`i~zHCvF>=2DCo?EgF8go&$%`3(L%QzR83o^42qN^Wy+GgOOB8NiA1Y(jJD#_%$$C8}SicB~vPz_#6aYrq+V+20!Yjl|C7oHs;f|O6$#u1BMT;OB*7$dgJ<u`1}HX!qOWXv{sGjKO0kk5}%I60o_#Yb4!*ZWA5Xfsb^yu87pIyVH*=l>G$D+ef-HK>8*buf~b;Rl6^%(iYimDsM%26BDBi-9XAU1>+8}6tl#B`e80Z?NS3efjuxP9f@FXn9fEdZ0kBQ6W<75QV2JEHo~DYe^R?^TN<gdf*EcQJme;OB>@U=|ywom@2WUaY_3jimDuf9@3S_z!fEV=q{d)T{2$6KbZNZMD_K=NQA!j1njV2LQpT2%~w;{&g(8&hU5`A4fJ<dzDqV^7j;@r^4MyjK*Crh1>w1`|rAzB0`SSjNC2)j`C8~69?u<G)VL+)b<b|wNPA#yJ-BkvM#B9`p$Cj`m-r!W{^DvsQ#;BTP5gX&#yJANg>ouU%BB|j|2mq<CZZ{VWe1a&Y9v!Ng0I)``wMqrETG2|whqxdh)x2c;_VBS(?o|Ur>>rL*1WQ)iwxF7}@`!V}6M}@q~%ynAJoIS!7rSv2I5!_ow>i;7n^Lp-*2>l&Hv)%>>d(1sC?hFB^Cma0-dD=|5QA6uq1V}Yi{Rdyp&-w')).decode(),globals())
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
