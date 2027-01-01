package cn.badwor.scip;

final class ThemeState {
    static String theme="green"; static boolean alert;
    static void set(String t, boolean a){theme=("blue".equals(t)||"gold".equals(t)||"gray".equals(t))?t:"green";alert=a;}
    static int background(){return alert?0xff000000:"blue".equals(theme)?0xff09131f:"gold".equals(theme)?0xff18140e:"gray".equals(theme)?0xff101115:0xff0b0e0d;}
    static int ink(){return alert?0xffff998a:"blue".equals(theme)?0xff96d5ff:"gold".equals(theme)?0xffffd28b:"gray".equals(theme)?0xffe9e9ed:0xff9ef2c6;}
    static int edge(){return alert?0xff66332f:"blue".equals(theme)?0xff304f69:"gold".equals(theme)?0xff655334:"gray".equals(theme)?0xff474952:0xff34574a;}
    static int panel(){return alert?0xff100c0c:"blue".equals(theme)?0xff102338:"gold".equals(theme)?0xff292217:"gray".equals(theme)?0xff202127:0xff10231d;}
    static String css(String t,String what){if("bg".equals(what))return "blue".equals(t)?"#09131f":"gold".equals(t)?"#18140e":"gray".equals(t)?"#101115":"#0b0e0d";return "blue".equals(t)?"#96d5ff":"gold".equals(t)?"#ffd28b":"gray".equals(t)?"#e9e9ed":"#9ef2c6";}
}
