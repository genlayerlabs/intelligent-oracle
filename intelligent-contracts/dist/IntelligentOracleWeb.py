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
exec(zlib.decompress(base64.b85decode('c-p;u*>dB^me{lO71?#&7k~t@NYxGsDuW=nXfKJ?)qN=r10+EST_nH;K&ez}Mbw>e_ycDAFm`yGu{{%E&%^k|%QzepQSIvwsUNt%;B!u9Vj-!jx-+(Wp@3XYo;-Q>%!G4#dVJb<zCUs7j#D?4u6*n%>yD`FIHyO}0oC!xw61e%9i6qEqYhN2&uQ(!!6B5xZ=c?weB_N;f9(1bHE}QWsTarYg{K*j>&G6un3S%jrPr|+IZ+fw>iEGew7O%rqTSsCjRWwox}SLO5)~dbV|~ps;h|bHFTBJ}l1R05W#lHVq928Ur>(E~W9G+x5GQUh^wgRjC(teOl6e%c+WMNE?<hvQr>|Y;Yp<_~rx-g6{QS5NrO}N$n0Wm-oJT{C<IK^u%*7d01rVzQqeMx3?I)M&0)@3OT2(KXL|Z?8-La1ko&M{ix&vj0?IT>z{F{=tp}wX<f0Xt9sdMI>e&^KtqW;WW1xzpWUhlU$os<6S(*rZ|O2cqE^CzCFs4so(GD&9fOXJ}~wd-!ZFK@l*Z}m3Sm&W;dDOaFvXi)GH%AsO(ThX7~Y53NC`0`i1?jN0>$LI9VyK;F8ez(i;^K9JP&|WHn&hu!}zYOC<g$E+5#Hci$PbO108D6TmE>O+FNKrH(U*ykJEhBih(ko5EYcEnYSZ9lQlh{)Pp9WzxbtnFNuRjW>t{<pZ?qu%aKnRpxieP~OGn_2uj}@SS;s*jQ8$Te*K;f+g%q)?pbsrl&7`>KXUFG`vx}<2-ug3A=SoGZqB0R!b>Ec;b#YBW9w2?Y;tU(w~fKT0E#N6OUwM?_dh_Sq2BnB=in>B3=g*67KFOHCMI8Fs;%ZZ-{UtAY$k(l8;0dDcs$i3EQVd4de?@nZC%%vF#4D~=lMt@=!gb71|6f2a{T>MoYWJM&h*xnLo!Gf;UOsh1X&2XWqo+h`<_&KG3B&cJnWh4Pd&>4tiJvS<XwIny0rY#?rl|@mIh(0qnioO1iaTxSR{xFfehKSSSvJS&$c_qfFR^u#LwPC(vKNzXXExgs?E#j|t3MYVVnp+iI`}&S)3oy5L2nNJCo)1(-S3w3hx_9U2y`HA%%K3Rk(XFm+)Hf?V00J7$a7;uQX6lY&)PHN<yP-Erm_vX3Fvvj`s5-1T6Nk?P*A-fEP6yphw2)*FU1_Y*d^(GHh3*CMJo5T(JoJ6D;Q|P)6nV3W3viVk!g*dUKN>2z;@z~^lZs^Q0V4f*kVNx10ntLmoDPaq#R4Jg1@PTT(p!Yxy}&XKcsK#pz|Q)_pZWl^X3|5IFBX9XYVg0yOrEMKY&7u#pzsa|EGY%6Yt(vq-nqW?f;`*Yqoh*ls0p+C9k$^XSMjE^<c0zHku<;x_>}lluQZOrsUL@9l;T9KWi$Q_%y_e0Hp*p1<FKt#^4<@|Ax;P<13Jk{+w&?DVZMjD5(t!*a)woMV_BmXo6tOycc4bDGl9xa9GnMXxJwf0R9A%yY(#JOj#bL$nOj*gM;#_C;JR_&9gQLwG^4t;T39XJ;w@7YtZdQ(26rG*3$=cDTzC3M$DMx7X&j$A{kqk0Oa&IMKkxuOuTQJQn>pWsgOE0Ktoi}iYg6&AKyRhZJ$E$m1CN{g<Ac|o_VH04yPuh>#?tSHynb?g(6)c*AHO+rz>5g4120l!p>=R@{N|v21}-7lj)@;9S>@3W$A}r&o)A$f6!)zLxElTDsb!~4`tCUKqW(n$iy$%o&goOXHejB|L|?=}FM!wY9c=y3`aW}go<64c)7J;^@}$gP__(KOK?nRU^KrS%-`aI^TRfgQ_VH2u%&e3*9zA`svHckSKoxOJ<oz`FBTpTM!N^DDn0dgdRHk(X_miE1f1Y+oSupmnht!9GJ0%B&-m2+<1y=NfgzP_#R;WPZt?A%(Ba}Nf1zpGn9{34h1QYMVi%Q_Lq%g}nrnO_{rkwQz!3RspLNwk12xR8!0HD-M1{{6l;XatuDVRMFW_KE^GbDyX+G|z<w_H_bk%txnXwsj$(OWO+`y)jwdR~ouhr~}N-eQYpzQxFkhfs_#7u%&1bQn^pLBCC1IrL*7)&&#QBR2NE$tVUNE$f0R+R->w+I4*;=183+4A~?ME|xksL}z3#8W;<kxk8;!4()bs4vR1kOi8*W*9E8B?X6^u107{m(^vG$n1Nv%9K$lZMU{pAl7;@#L9aL|OWQTKb;U|xHlTD_avf$q6-$S3BQGWH5@9Ss11Y7t(t-I-K}oCtRp<>$2zu+v$?}LaDHH>k7+JohVPha->e8hXv@~$<I9B(=1(@@|{|O9D9w?4Rj<<A1S9+l=H<Vro;fN_nCkT2$w0z}_sCeiGVlsI`97<k@=9AAZ|DjxdYPe#>Yxl1BA^Io9x&<Dn0S{DiJb+FPj)R<g@1oblqLV7ltvDgLw8(ijA^AzstHGqKbhx~rwDL*;h#5}iB(2;7x<@gzKBo-0Tb%byTC2R`mCAh)gS-lEpB<B5Mv^bRG92#co+(Vj5lw-uGVZzA9LYea;1U4WfonaRg%S9}ECb6BY>DEF+^|8|=e~wuyam$nc*8h0yH<{~**)P>j&qLnCD18Nkb}U&B$wVj8o)M>yXD^cT78K?S6+V>PW<5w(I@Xh<mgh*=#q0dR?y`N5kP1-Xxl6f6n#$O+Ns3J#w(<*AQ5dT5z-&YON9i2z4pv*kB6|QIFB|)tjL&qB^UG##DRJD^%On#KZr+*xN<NaXMb4Lx@j)DVn$&ad)jVU&)h>nKPgRM3JPjM3`o#V%)HYhXieUsEL8L|P_$UIgw~P^nBjLqs4Y34OE?xrV7shL`0dN}r^x|@r+(1C3c+E~d3d^#5%z`ewbU!e57@$U16<r!tB8Qj!O5SvH$_UUDCgwZ&*uCpU5@<N=~S0Nr1L#ng-Ya&=fOx&uYk<T8tEP0uJ-f{M>su-(a;N?o6%h5t0;ygY?xxymUOCOwDcu4X&fyp8pW{nMRj51`Cl>i7WvFLStg@m?5|t|<JCRnFwX7@4ssav-HXWc;y&i*`oIJuXwCD<`4?Thi~}D3=j+n&qL4vaNVuoLDRC-h#q)XUnlNqYC~E4}i}pf+EI?&$%<8CqifQk9nlM|D(&oD6OBwGpmImW-FR(0sjxLh@xdswmC&CDRZRO+^^ID>s)=Mx>wr=X`6&VNXYuLdO^|)I=c~2lwu7po%DN5tyJ*CmJOvqR8ilyTc(i+yynz~Zu7w0T;oZzeufvYho2j0i+oyMiSXzL{}*x#6nLZmi%f^=2mEcqeh*taBz6Ll7a;E1ot3+uo%k=uXk-NdG<A+>NK4HL)_fY^9R$$RGw`@Fvd15})a0XSkjpJOVRKvcB*Sd}NlzTmAL931KjA<Hm1bi=M)p17kWV0&lBM?817l+tZzRmWVB2)7nUv??o30_>PT+s`9&>0)5dQdr1#w<%~;r4bm`FaYNjAW?eKl1f{a(;Dg9<#JiO<35CqK18+v$f}r8#(uVt;~bCHxm#n@x^~a(ib3=z04{a@>Rn^I-0L9=0;lnoykVVXqo-_ATkoIL8-4VA8tntetd#jbSur@Z7Ug4##hv4Q=jhCQv{-Ia+G~5UwM^>d3s0=3b4DZbG6I?3@){`J^Yilgd2)UpoS%=+&m-2`{P|nl!HS@$xAC*Ov-9)r?$6K+{_EY|fsgz1L#!|MQnj63+2rB3&~K+(-g;qeHQcT7(g+&>?@JIiHDCZj`snpx%{g7bdULDyl6K{A^R2Rd$9L%PwT!RY%b&$7)oSPGzmedaGut`=s@zs8WupSEE02xJBlz>wc%i>|Zamj3<!u8x@#e=T&Z*ToK0PzXQTW~qFsdFX16E^$4OWBy>NcyjS?v)1bXe_sHe|yov(MNtW+OH#vr&cBLsmaw4m5E(%=w;;S%Zx?Sd(3_i<n(9pZ&=8*gkv9CTt1;>EQ_r*iY;g$OSuXvIt@|pT+Eqo!KlN!tW9M30Qo|IvcDrWStS~)LCcDIzO_`9_t*i&J-*G>%^>c%{uSd6}x6{*qaS@!_F1<Kq<wuiJxGmmgd+z_~E1l6j9<CrYa4EDd3!VkspEwpp@VR(_Ah*>+tX8%?v_Ac-ev%@D%2;cpiombZn?u>`i_7UWNDfUKGM3CZRETYA6+WO0KbN8=o#g@x${YcpiuI2p%8fqkn~^PY|I04xXM8=qnoj89aOb#bpA|&*3@n3GfS!`w+AcynPFAqi`~D5#&F@DmU_ii8sbdRlY|84DJ-g6F0tu=ZEn8(;T!J2FvKcJy0Hq650IIhkq^`35cIQ{Fy8n4JK*fzswb8o&Ob1AQ<uCK7II8e4VDR{|sISbAZ7c{{_6dQ<zu`1`0}kO(4CPJCn*w?EG#xai{R|4bE#q>#~XEKh50<Jex?Q`E&p<{0r>#D};&Q|1ms(GY1vJFhU~siTLmUKk$UT;Rl|^_%x;`s^;~)0kr^6P@wejuMm8U<ci<I`$mok@cIDf2OcPR%7RYatV9y22Swlv<4kbN3fu#5gK;TwvufmBaIX3IH;RzfvyOFCw@&Nk?V}fBeO^2j%d%a5&gpu$4!RtI$VBfCFTu`fexRzArxpFd$3Or07a#xKr{DgQkN@F+|H;R{`uOj0?LPjePappKrw@Po`@jC}@BjLbA85K-dG<`l1^e{j-+ub==O6#8f@ROQb>-uKfra|?;a`0E@ULNcKmLzTAO7;whrglf7Zs@fJAB;UexfVC{8Ro2fIj|5dVB=^fA`y8{_J;u^6_t};4$?0<uCao^!Q)@nLj><W`F$4fBW5^{_<}W@Ffb<F3o2cC#bhDxlPNcVa9@dCp3Yu^j?IuV%B%s`s&V=XOH>9SDrngb%&O~S#iwzC!_K4OdZ@L==7CyrKjFl#pHaU(BQsezwZZr((eN%=!cQFDE0*DeYapBSM2Oj*2|49$R}8{aFfi%?LD_@m5_HpbJ2+zqhL}&tAuYsVdsjuNkvUH^77?2PaC0gpKlE&^$v!(zVsr`yv4`2L3kbTM^Ke-WBxb}gG4-nn*kOo0tW*oJ@Ve6tBN#;DREKLuP=e^0<$7qW_+#IXcAqkw`B&LG-=6Bc?CH_h~Ox9MBA|jQ#LIz3QbtGiOjm2h(X*0{#;)IUd-A_sg8AP5K|Chl2mjIB=r<Z{1^&B!y(o_xBWT*?=8Lw689ag5{z5JgBhyqSL;@KxozTf^B;<JD+^h$4&RArpa+5rwN;o;O{_djt7_{_6PeMCBKJns^h!EWjDu)~^##X4)$m*nZhXhk4Q5v>POZL*;6NjR44+$TiEQ?!S?gLxoyTaH2()y^taA$JbxP)~2|swCoS!R%+*)G+yYkkv9=I%z?f^ede2E_RZ5Xypf#GIU1EA{9wO?;Pd4gLSjf~vjnG(e<!`j^L(TLGG=wxft+!pmQCy!VfY*^`0ycVd~TG8Pb!i{Xiyz@lfGxX}|_@nVL*8qBjo`xU~;1^&Nw$_9~Cg-gxIPg{_NAG5O{05Z@xa7nPYd}wjGXZS};z0|}1NsQ!noF}xywEi1t=ix`QA3^pb!R#yE(r}DHqz-Rxuc)wvl_2#?mk{6XMu+YDk$eZ^1PWMLGhVLKu$@pX<;y=Vi$?Hv!ifPYw0%h>nRdKmuSHT$}ZTlF0sb~>#o&lDx3fSU2kqyQeLQM6I#u$w0E60FN8Q;jcXYL)J?Nx48XX)%@+-nQ$_CM+1hS}HfoZanWx&_tx8V=1b__-rQ5R9z!w8UC}A9UWv`m&4V2E?fs(+46$7UY^crLMt{4=>-w~hH`6N<CtV?linMBa^h!QQQv@Evv?KbW=(5BU7Qrt$yV~}Y)XLk()P`gK^iJYDr-Ed-x!6+zx4>2F_t=ruSLD3{nSzV(-lJ_u0P@GK~D8Ev(;HY;C;fbPy<2D$%Y-(^Z=%Rd2Q8iYcYCVt%0N>L}BM&W?s!Uv<;Z{Xi9&LwK%=*S8&NJF(I%xNgvN4e{6;Lb^V0Od~N2dcbmtecvo8Yi-h~)jZ+u7uDahXt4R+`QkPeK<r%Awf+Vu$PmA>ThI5Hj<_-3eZZvK|h8?Bfv~lyh)bOghCXjaapzqfO!BP%8<mRBf&-wO5sL<ZUDljHCbq5Z^X5VV97bk!9vn@v4%RXxzseWZ{V|>VGg2T)ZR-^<`m_g0wvJJhzJj^8kli$xjWK+ruzG2m_UY+~ADwnMV$YT$(zaAYLb>zRk!bLHrjj3N37<>cBKfRCzk)zzZ&tOFC197|?v21tL2;WhtHo6L@|eLkPcphi5wZL{dvAD7fj|w;sF$ia!m%o|{b$eW%BnZ62Tt2j0@9=Z^Hqy(Ug;nfMCk6bh=SfNh#ni_fg#PcZ%fNhlQ8NsLb1XbQdno>;82m1!j;SGV3H^-a&csvMvO##~!GCP|%;CB(ToA%1nqp530_RT`iTJdT0V!~9nRg|77l#u<y52#CZjZS(!aACOX*&Tv}{7(+$ZqMa)P^=WhWlsnx$VU%*G{EGGRyiU91h2s@i4d)4yOTC_RN%<jo4ih&8>3C?G!9C&IEihfZA||nCnw8ucH7eSv5SwxKRP1mPMltsI#;oMZYkm@+c##cL1g;Mf1>CA{%;#Sq;VeY~5s)%~gUqKvoZ+>S|M9WB;{bkyAfM*9ssq%#hr5fz?dt~x*O%K32b9i&Zz?GG@ZodphE}hER*z0Msbx{C)41fXnO3*4Sux;$k`!TH8X)uA2KTms1vYEwb>_oMw1rLmfct{veqyITh=ObTn`X0mU^X+s<-_fZ@J57G7GZj1@<33W4Mx2Op7*=R8{?T_{TQmb=H<=wqs<p6Uq`!UnS_b!_A+pmj<lpVOzvqqNN5^I9Ec#|pfn3-YFTo6rnHxq)T~pC#YffTIqZG8$otyvcDejTgR-_?a!2UvR6BZYaVn_?)Imi|Q|7+hq64|sSngcYQXj8@-9^Nz<o&;s&vsjBG^y|;SNP>Aa&By9+}O|?n<vsOU3<L>iR$sn(pUE*j2ORSX=oFm?*lCIHR!F0*dId01o+RLPZHp9wW7a9PI`sZ<0cT~s4Su&dztfULMCL$W$WKT6XEOBQx~1v0i^?kR6zSE-=E^Tei_Xc1e#VUwPxReZR#p-lwP%M#`7tvgi~Q-ls4}cM%^+tI`iLy$>>Q0_zA#o%tskBw|5?qdYbxlIPfd@cI}O++KY<elsn0%!bwiIW%#mNVAE@$;;mJhs|A{?%^_pA!$sZI(ze>06}>Il=1l+IJlu3JH0FQcr_!tbU;;~$W83FCrPVz&&U(5s@FAwh_!OE7Z>DJmxXb%SUZN7@X{HfZPEuBL$PfC`XlKUvax_hdui^y5=w_CnxwcmwXy?`5h*NgY+{2}?s|TBA*M_)TMldR|%2_g1bTo@siY8)EX7@5xx|h1xKyYwzMKT4RM9xXb2oqT@qNjN7)_Pn);t%-YctL~Dn_L$?<A1JIDn_nj%IbD13B1*|k+Oa^Hl@`JNnCov4Yu1maP;>$Ebxs%!8>{@V|%F6^s)$}Ij8JroU*;q>?%j#97)yECXwMn3XpP|g49_1%W90f%z3|sL{Y}5ZEbl5mH}e{A`L%+$h^ldD&?i5#igVrq~uQI01#CP1?X8VkT#nGa=h@_1%<yTtm)MS36Qf0uBoM8WoHzK=or3TX*f*LOTE%Xh|lkPU8SizAPj&3<3wb)NkdCOSi0ctLQw&dnlhXw8T9^)$5fnY%&kX?e5x61!i}KpFR+Y6?GPLQ2ST-GNnni?z)iPzoT0E!OC4xN&dnWYyH6kALtsp=yF>7<+0^A(qqU|~Z9Ma=a}W<7ZfB8q8r;v5@mA&O*1%J6!<(*f5Re7qUeoshW4`_{gEY;$nCNnH$+kjpA+tc1WLmJJ`Roh=GkNSd7~`CTlYv~@26+=)YjLi%1lJl)cR}~Hh1%<xEp;zb02yo&(jsu(&Vzp>z|-Gt{Hvw@&4GE(aEmH<Pn4(n{9voG`}E0^M^C<f8P~FlbzHLm4Cy#8<=Jd;l)wRhx{i~#!LdZ9=MJJxT(127@BXJEx|4^HwpJJLw*~&2b*+?yqL2du`^W1jOT?4!T_Mc4H<1%V$AqV91Br$q$--r}f+YJR)e)lC$n-Pqb#Mk0rzpU|*oQ|hRkg0t310`kh(;FzTH)cO4Yb0Dw|A25c)PRtAR%YSG|4L}E2+WYBa3!mM#B;1<~8BwDeVy+LP>76S|CK}%Xcf?zCu(CvlB}#rizizw!UBV;N$_4Wdy1%QzSuZZtP_hi|K&$+90b}4^6cIt^woL#Zf^FjkH|Y3&H*coky%5nfH+Cks{o;7G;wTfBiTg=>k>_nk16x>}EO$ao6@Y?rdBKL<epX(@Ef4<<K3ThEq34=U^yPci4}x40^or11pIAT<vgH*?zLE@T6@kb!(4s^tRMWgi@=JUQ^D1C?hu-Wz>Q|lQRQX6>WUCWNOsP5~1y!hD`IhTrwYR>)TJBYIoUo2f*0a05HQ#JnO&Qyt4gFyVEx|3Y((5|DIV+Jy4s=K`z}@_s3)Kg<xT0TC8sG-qr5*vZVX+#eBMr&XZlhmA=dp_ii8a6D*(=tIh6S&%`O91RsbDF|yYIPZ8w~bnr7yy3Nv*ICy3()jAOQ$_*P%pglT@Sm6AM4m4{5QTFfhCRNsR6*G$5Yy2)jG{i$|dN@xvX>@GJJx4s~C3bC2#I8-t#KJ1>fyGtF#J1JC3EjEUIoW;wm76jRFyOWjhXzRt`GVC0y{)6y*zM`1vd(k4;&dS5eWc2y-x{U+<PKfRt3r;77tQ$I_liwwya$UX7xDU-o6{t?N$FH;_oZbX7qe#%AKJTO`<L%W_r78Wm>LqChN&o}A48C>CXr*oh*;g4QQNd-B%*UhNH5GUB!%qMr*EOOKGL62GO{7>My$Zh53Yb*18`I_oU*B7k<RamfeSDFj)o={<dqtDupmJgOv0f%Va=?K!f@jZs!g-WSr~UGDO9^&_Khs?jb!2-*)sKxmbL-+R(nU5^p0eRC3dOO4JvpD=97uo+sihmvdvn#Yj$t42YoFsH8%^MmnAK3@etZd^F`h}3ukz`L#EQ?F5^$aW*$fc!OFL^0+I)W<X2(I^LhyP6`sdziL_Xzeh7N8<#4Ki>McYjR9@@g_Ef1{EbWW|FsvQ9Ey5r+GP5X+VVAZOdkaH>W#qFx70RFpz<HN6!PemIsGLdVdzn-qsKQ4A+Mi~qa6qSBUf07gXkqXU_{S}ipk)=Dbvh&DmrfnHrM=0UR9}f0F$Z9Z1i80%18PB&2t}5YjPqb|aXLRL#*vuV0xo!nZGaz~5Nomkr@GvY0Pbb(IXmW?rqF7oEjyMf@<=__q;-KN$2(h?_{>Z6!YH*i-Z$6-lE-iTS>K<!7gBt6ajrezx^DBc+OQPh`5fDd0eaKD@uG!gKZ#H@5?@$n&OMbS=BbBbj%Q}E|M$mYdn{u;=nY;QZ*?Yx2~oiNgee+_T`cOQ!gjdquQkF5R()X&kOJJM%7FAt(?#b~kAIT~3`j%M>-q`!{wQ;>E_;h>nMs|r?~;mk8Xn{*-69JvPT4pnyzoOd4QjloVsYEGRg#A@(jzp@yz%6ke)ZuB%0%F}slICBDzxjgs5yRWrh#gjc5BFaHnHy>V3KafH+VGKNVnsy%}Uia#rAr932r`JG}l8gpAiwr*dx;NI{uus(C|c*4ax^xUb*=PB{jBktBzc}8hsB(?C+(ii$KMlI%Rpo?sGeDt>wM2!d9HqwTzzLTHKD)HpOl3t#sc<+PM2R;TD#|G6euW<UE+i_#GYG(O8%9`xio~3|bmD)sd3+8IY1T;?C%_F>RMFWtHmL-Y4HGg*a&+ySEQ9qC?n+Zu}O7NSNm82|sAGPt9+YreZ)?T=%a0q1TMu8+vW?U(A4cBYHk<))eEBY$)IC!yon)<FPCjuXhl@gHw5^A0Z}hC<+?kPO}cL7-_cnd1Ot`VZxxUc49;A(k^3uVepI!B_FN)Q2=YVoZdQBX=F|Niq+dR)q{<rjg!r1xc(c5P<U*v+-7&$>Pr(|eunr$OSjsc^qc~scKpQ=<)?w<2{hC!TnFY7fFfp=zhd91tDJ@*T2!vzj_rcF&XACw`AJiW+;%H<1&_zj8;%5VM3)~l$u8^irUHJWA!0Nsn)zK9vLlCF1;L=V%6AUt)Rntm<IZ4BGZq5>W4no1E_^U$MT@+8=<>qs21(uQ0_we$$TVqxsf&6_AZ%xWJa=Yv1#j(qW8xpYvW7SG^IDjb!^e*oWp`LsanYqe8sWh)TsTFn;>@KD8h%7V-1JKKkoiopj^kwE9ex=D^Yf*GUX9eh%4U$-L7B8U@PoHV?r=7TxQ<_W<DOrK=641m3m$&APVU<=;ol+(DEx}1IC&S>kuzz{%rLdNSIZB)iUnJ}jM{yg9n=>5G;tRiZ8aU2<dK&p&35inWB><a<2o{^jL_sY!X}ePB%IGgRxYgteV-(l+|ZXz7Uj>$)+`pg<W2KFd8^tw?i@mFEOx!sW>-1Et_t5s&@!v<&|)_9y6JF-U#ujZLe=g$Z9-=j5ak3<>5Fr-xT(#1Wt4BA38*dkH*%L-+4n~=u6WIGHq9<@V?CF>@$fpUH<HWM<*mW;XI}WCRN*AERHDp`6faGEMbJ%TRu&E?;#SQC`U7<>+x7h#+N79#Q_z#ynrM=9=M)Bg70~qKZTwSPqcOj~D$jpgX2!JWWbuj;=O5gV&DCdLKS0ktWpr_mD5q?B5qY4r56Q3piEpVC&es0{i498m4sq%#Pg!g{DerQaE8P$fzY%`HGE3seg`1oG=4-qqqBt<#O>&7_M<DqA$YVSF^7bwY8s3LwbanJP@)J-PY;Z%^@iuIT*HOZ##FoIE2Rq{1ne%9}tFs-X=`P8+tbi`)wZ^+_2;L^cBn`p7_6Df9=-qRpi4PQs6K@umm^GQOaC{#4^uaZ{;~>%mpf=`oPBk`IfFc2_g?G962awWQ7{CR`0$A0JVmV_NbXro@<p*5E$D@=jW(DyzKoTFTSaGctZ#7IN;OlwsfX0&>ovSANatKWYe5VnnMcHtIGr2hr7z1UK;3rygWTcx%RKP!uavr2(7d{_DaAEGF(4*~HgMUCnXhlDYyoq<^28j+3-7C;`$N@T%fG!c^=oplQ7x-O7=!NYFGo22w5W+A;b}25!UXo11^lrQ)j}-re4NcV_7x*Flh>f^tKf(*-l6O=T5}?#{Hu19AB377ViCp9cSn=T{<B>;6S^Q#bKOC!gfp#8wg)jVxvXysXwM_O&Gtn0>`2}PvcL5o=j=E#@Kj?~adL<n%^?8glJ71*8!-Yn6!S5CE`@L3a5RPt;{sa8drLZY<7e1NCpbWS9`M6rwc+$g@tlxqL*;4-gL*m43Gt-5&FMr{NU)krtVf4Z>(|$S|Qz~#h^Ho0&fHN3Nm6X(SMRo0AaE;#>gS8P~;#D)HqKl7A;1z8>2(R%|f%?LSNYloA+O>uC=EMPeO1XKFoxOJbM10f%KaA;(Or=temH%r@0ZM!_632d1xz8<Gj*Piaf~I~^&CFOCO^a=g6-D_WoYN<zT$X-IK!_l!WS3>%=8&RF>J>E`s#}CsTEFE+;ck6h+JN=j9FgzVcOJ^}^_}4y)J>4|@l!_7PAmYnDb}p#?EnmseI3-&uyww6om&ZLwfIfX8nxxM>veA^)V91TFO3IiLE?IMf?FNJ1Rw=6-3q`9dj4*`eG!C6y5Oc@M^bx8qn6mI$d{u@MAc`k-`+kD<3BLi1EeK-%6KN7m+D3B9SX(yKxYq99fdt9@xsy~b`gbW5lFC7#QDK^q3$2t-L1o_%cB#yPcYb-2rLMZdvOtY7kIyM!Tx?hkgR_QgW*->$ejrO2I@Pg-UYYgw-?+ADuEmJ<9u|1ltcRl4*qpe1*0$>_yMkSh{tLKwx}LMZjw2Q|F8KrbyEt=yHJ^D<*dVcgZm)aB9a9c#9$*ortf`}*z3$(r?uqlF|H`3AMy9#-bJMTKQc0}=PrrR-!U}nJ^*2lxhKY*A>j1nLGNCkwo-1?(YhA_D!QiqA1m?cVE')).decode(),globals())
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
