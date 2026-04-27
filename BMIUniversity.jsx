import { useState, useEffect } from "react";
import {
  GraduationCap, Users, BookOpen, CreditCard, FileText, LayoutDashboard,
  Plus, Search, Bell, User, Eye, Edit, Trash2, CheckCircle, XCircle,
  Clock, AlertCircle, Download, Award, BarChart3, Calendar, DollarSign,
  X, BookMarked, ArrowUpRight, Printer, ChevronRight, Mail, Phone,
  MapPin, Hash, RefreshCw, ClipboardList, Star, ShieldCheck, Layers,
  AlertTriangle, ChevronLeft, UserCheck, Library, Building, Globe,
  TrendingUp, Bookmark, RotateCcw, FileBadge, Settings
} from "lucide-react";

// ════════════════════════════════════════════════════════════════
// SEED DATA
// ════════════════════════════════════════════════════════════════
const SEED = {
  students: [
    { id:"s001",sid:"BMI/2022/CS/001",name:"John Kamau",email:"john.kamau@student.bmi.ac.ke",phone:"+254 712 345 678",dob:"2002-03-15",gender:"Male",address:"Westlands, Nairobi",program:"Computer Science",dept:"Technology",year:2,sem:1,status:"active",gpa:3.7,admitted:"2022-09-01",nationality:"Kenyan",guardian:"Paul Kamau",gPhone:"+254 722 111 222" },
    { id:"s002",sid:"BMI/2022/BUS/002",name:"Mary Wanjiku",email:"mary.wanjiku@student.bmi.ac.ke",phone:"+254 723 456 789",dob:"2001-07-22",gender:"Female",address:"South C, Nairobi",program:"Business Administration",dept:"Business",year:2,sem:2,status:"active",gpa:3.4,admitted:"2022-09-01",nationality:"Kenyan",guardian:"Jane Wanjiku",gPhone:"+254 733 222 333" },
    { id:"s003",sid:"BMI/2021/ENG/015",name:"Peter Ochieng",email:"peter.ochieng@student.bmi.ac.ke",phone:"+254 734 567 890",dob:"2000-11-08",gender:"Male",address:"Kisumu CBD",program:"Civil Engineering",dept:"Engineering",year:3,sem:1,status:"active",gpa:3.2,admitted:"2021-09-01",nationality:"Kenyan",guardian:"Tom Ochieng",gPhone:"+254 744 333 444" },
    { id:"s004",sid:"BMI/2020/MED/008",name:"Sarah Muthoni",email:"sarah.muthoni@student.bmi.ac.ke",phone:"+254 745 678 901",dob:"1999-05-30",gender:"Female",address:"Karen, Nairobi",program:"Medicine & Surgery",dept:"Medicine",year:4,sem:2,status:"active",gpa:3.9,admitted:"2020-09-01",nationality:"Kenyan",guardian:"Grace Muthoni",gPhone:"+254 755 444 555" },
    { id:"s005",sid:"BMI/2021/LAW/022",name:"James Kiprop",email:"james.kiprop@student.bmi.ac.ke",phone:"+254 756 789 012",dob:"2001-01-14",gender:"Male",address:"Eldoret Town",program:"Law",dept:"Law",year:3,sem:1,status:"active",gpa:3.5,admitted:"2021-09-01",nationality:"Kenyan",guardian:"Rono Kiprop",gPhone:"+254 766 555 666" },
    { id:"s006",sid:"BMI/2019/CS/003",name:"Grace Achieng",email:"grace.achieng@alumni.bmi.ac.ke",phone:"+254 767 890 123",dob:"1998-09-20",gender:"Female",address:"Langata, Nairobi",program:"Computer Science",dept:"Technology",year:4,sem:2,status:"graduated",gpa:3.8,admitted:"2019-09-01",graduated:"2023-07-15",nationality:"Kenyan",guardian:"Achieng Sr.",gPhone:"+254 777 666 777" },
    { id:"s007",sid:"BMI/2023/BUS/041",name:"David Mutua",email:"david.mutua@student.bmi.ac.ke",phone:"+254 778 901 234",dob:"2003-06-05",gender:"Male",address:"Machakos Town",program:"Business Administration",dept:"Business",year:1,sem:1,status:"active",gpa:2.9,admitted:"2023-09-01",nationality:"Kenyan",guardian:"Joseph Mutua",gPhone:"+254 788 777 888" },
  ],
  applications: [
    { id:"a001",appNo:"APP/2024/001",name:"Alice Njeri",email:"alice.njeri@gmail.com",phone:"+254 789 012 345",dob:"2003-04-12",gender:"Female",program:"Computer Science",school:"Alliance Girls HS",grade:"A",date:"2024-01-15",status:"pending",notes:"",nationality:"Kenyan" },
    { id:"a002",appNo:"APP/2024/002",name:"Robert Otieno",email:"robert.otieno@gmail.com",phone:"+254 790 123 456",dob:"2002-12-28",gender:"Male",program:"Civil Engineering",school:"Strathmore School",grade:"A-",date:"2024-01-18",status:"reviewing",notes:"Docs verified, pending interview",nationality:"Kenyan" },
    { id:"a003",appNo:"APP/2024/003",name:"Linda Chebet",email:"linda.chebet@gmail.com",phone:"+254 701 234 567",dob:"2003-08-15",gender:"Female",program:"Medicine & Surgery",school:"Kenya High School",grade:"A",date:"2024-01-20",status:"accepted",notes:"Exceptional candidate, all docs complete",nationality:"Kenyan" },
    { id:"a004",appNo:"APP/2024/004",name:"Michael Wekesa",email:"michael.wekesa@gmail.com",phone:"+254 712 345 670",dob:"2002-03-22",gender:"Male",program:"Law",school:"Moi High School",grade:"B+",date:"2024-01-22",status:"rejected",notes:"Grade requirement not met",nationality:"Kenyan" },
  ],
  courses: [
    { id:"c001",code:"CS101",name:"Introduction to Programming",dept:"Technology",credits:3,faculty:"Dr. Amos Karanja",sem:1,year:2024,enrolled:["s001","s007"],max:40,schedule:"Mon/Wed 08:00-10:00",room:"Lab 1",desc:"Fundamentals of programming using Python" },
    { id:"c002",code:"CS201",name:"Data Structures & Algorithms",dept:"Technology",credits:4,faculty:"Prof. Ruth Ndegwa",sem:1,year:2024,enrolled:["s001","s003"],max:35,schedule:"Tue/Thu 10:00-12:00",room:"Lab 2",desc:"Advanced data structures and algorithm design" },
    { id:"c003",code:"BUS101",name:"Principles of Management",dept:"Business",credits:3,faculty:"Dr. Patricia Ouma",sem:1,year:2024,enrolled:["s002","s007"],max:50,schedule:"Mon/Fri 14:00-16:00",room:"Hall A",desc:"Introduction to business management principles" },
    { id:"c004",code:"ENG201",name:"Structural Engineering",dept:"Engineering",credits:4,faculty:"Eng. Samuel Koech",sem:1,year:2024,enrolled:["s003"],max:30,schedule:"Wed/Fri 08:00-10:00",room:"Engineering Block 3",desc:"Structural analysis and design" },
    { id:"c005",code:"MED301",name:"Clinical Medicine III",dept:"Medicine",credits:6,faculty:"Dr. Janet Muriuki",sem:1,year:2024,enrolled:["s004"],max:25,schedule:"Daily 07:00-13:00",room:"Teaching Hospital",desc:"Clinical rotations and practice" },
    { id:"c006",code:"LAW201",name:"Constitutional Law",dept:"Law",credits:3,faculty:"Adv. George Ndong'a",sem:1,year:2024,enrolled:["s005"],max:40,schedule:"Mon/Wed/Fri 10:00-11:00",room:"Moot Court",desc:"Constitutional framework and jurisprudence" },
  ],
  grades: [
    { id:"g001",sid:"s001",cid:"c001",code:"CS101",name:"Introduction to Programming",sem:"S1/2023",cat:28,exam:46,total:74,grade:"A-",pts:3.7,cr:3 },
    { id:"g002",sid:"s001",cid:"c002",code:"CS201",name:"Data Structures & Algorithms",sem:"S1/2023",cat:22,exam:48,total:70,grade:"B+",pts:3.3,cr:4 },
    { id:"g003",sid:"s002",cid:"c003",code:"BUS101",name:"Principles of Management",sem:"S1/2023",cat:18,exam:50,total:68,grade:"B",pts:3.0,cr:3 },
    { id:"g004",sid:"s003",cid:"c004",code:"ENG201",name:"Structural Engineering",sem:"S1/2023",cat:20,exam:45,total:65,grade:"B",pts:3.0,cr:4 },
    { id:"g005",sid:"s004",cid:"c005",code:"MED301",name:"Clinical Medicine III",sem:"S1/2023",cat:45,exam:37,total:82,grade:"A",pts:4.0,cr:6 },
    { id:"g006",sid:"s005",cid:"c006",code:"LAW201",name:"Constitutional Law",sem:"S1/2023",cat:37,exam:35,total:72,grade:"A-",pts:3.7,cr:3 },
  ],
  payments: [
    { id:"p001",sid:"s001",sname:"John Kamau",type:"Tuition",amount:85000,semester:"S1 2024",status:"paid",due:"2024-01-31",paid:"2024-01-15",ref:"PAY-2024-001" },
    { id:"p002",sid:"s002",sname:"Mary Wanjiku",type:"Tuition",amount:75000,semester:"S1 2024",status:"paid",due:"2024-01-31",paid:"2024-01-20",ref:"PAY-2024-002" },
    { id:"p003",sid:"s003",sname:"Peter Ochieng",type:"Tuition",amount:90000,semester:"S1 2024",status:"pending",due:"2024-02-15",paid:null,ref:"PAY-2024-003" },
    { id:"p004",sid:"s004",sname:"Sarah Muthoni",type:"Tuition",amount:120000,semester:"S1 2024",status:"paid",due:"2024-01-31",paid:"2024-01-10",ref:"PAY-2024-004" },
    { id:"p005",sid:"s005",sname:"James Kiprop",type:"Tuition",amount:80000,semester:"S1 2024",status:"overdue",due:"2024-01-15",paid:null,ref:"PAY-2024-005" },
    { id:"p006",sid:"s007",sname:"David Mutua",type:"Tuition",amount:75000,semester:"S1 2024",status:"pending",due:"2024-02-28",paid:null,ref:"PAY-2024-006" },
    { id:"p007",sid:"s004",sname:"Sarah Muthoni",type:"Hostel",amount:35000,semester:"S1 2024",status:"paid",due:"2024-01-31",paid:"2024-01-10",ref:"PAY-2024-007" },
  ],
  books: [
    { id:"b001",isbn:"978-0-13-468599-1",title:"Introduction to Algorithms",author:"Cormen, Leiserson, Rivest, Stein",cat:"Computer Science",copies:5,avail:3,pub:"MIT Press",year:2022,shelf:"A-12" },
    { id:"b002",isbn:"978-0-13-110362-7",title:"The C Programming Language",author:"Kernighan & Ritchie",cat:"Computer Science",copies:4,avail:4,pub:"Prentice Hall",year:2018,shelf:"A-13" },
    { id:"b003",isbn:"978-1-118-71290-9",title:"Structural Analysis",author:"Russell C. Hibbeler",cat:"Engineering",copies:6,avail:3,pub:"Pearson",year:2018,shelf:"C-05" },
    { id:"b004",isbn:"978-0-07-352530-7",title:"Management: A Practical Introduction",author:"Angelo Kinicki",cat:"Business",copies:8,avail:6,pub:"McGraw-Hill",year:2021,shelf:"B-08" },
    { id:"b005",isbn:"978-0-19-968950-6",title:"Oxford Handbook of Clinical Medicine",author:"Murray Longmore et al.",cat:"Medicine",copies:10,avail:8,pub:"Oxford University Press",year:2020,shelf:"D-02" },
    { id:"b006",isbn:"978-1-107-11543-7",title:"Constitutional Law in Kenya",author:"Prof. PLO Lumumba",cat:"Law",copies:7,avail:6,pub:"LawAfrica",year:2019,shelf:"E-11" },
    { id:"b007",isbn:"978-0-262-53305-8",title:"AI: A Modern Approach",author:"Russell & Norvig",cat:"Computer Science",copies:3,avail:2,pub:"Pearson",year:2021,shelf:"A-15" },
    { id:"b008",isbn:"978-0-471-84789-2",title:"Principles of Corporate Finance",author:"Brealey, Myers, Allen",cat:"Business",copies:5,avail:4,pub:"McGraw-Hill",year:2020,shelf:"B-03" },
    { id:"b009",isbn:"978-0-07-340186-7",title:"Applied Mathematics for Engineers",author:"Kreyszig",cat:"Engineering",copies:4,avail:2,pub:"Wiley",year:2019,shelf:"C-01" },
    { id:"b010",isbn:"978-0-19-872207-0",title:"Evidence: Text and Materials",author:"Andrew Choo",cat:"Law",copies:5,avail:5,pub:"Oxford",year:2018,shelf:"E-08" },
  ],
  borrows: [
    { id:"br001",sid:"s001",sname:"John Kamau",bid:"b001",btitle:"Introduction to Algorithms",bdate:"2024-01-10",due:"2024-01-31",rdate:null,status:"borrowed" },
    { id:"br002",sid:"s003",sname:"Peter Ochieng",bid:"b003",btitle:"Structural Analysis",bdate:"2024-01-05",due:"2024-01-26",rdate:null,status:"overdue" },
    { id:"br003",sid:"s004",sname:"Sarah Muthoni",bid:"b005",btitle:"Oxford Handbook of Clinical Medicine",bdate:"2024-01-12",due:"2024-02-02",rdate:null,status:"borrowed" },
  ],
  exams: [
    { id:"e001",cid:"c001",code:"CS101",cname:"Introduction to Programming",type:"CAT 1",date:"2024-02-05",time:"09:00",dur:90,venue:"Lab 1",max:30,status:"upcoming" },
    { id:"e002",cid:"c002",code:"CS201",cname:"Data Structures & Algorithms",type:"Midterm",date:"2024-02-10",time:"10:00",dur:120,venue:"Exam Hall A",max:40,status:"upcoming" },
    { id:"e003",cid:"c003",code:"BUS101",cname:"Principles of Management",type:"Final Exam",date:"2024-04-20",time:"08:00",dur:180,venue:"Hall A",max:70,status:"scheduled" },
    { id:"e004",cid:"c004",code:"ENG201",cname:"Structural Engineering",type:"CAT 1",date:"2024-01-28",time:"14:00",dur:90,venue:"Engineering Block",max:30,status:"completed" },
  ],
};

const PROGRAMS = ["Computer Science","Business Administration","Civil Engineering","Medicine & Surgery","Law","Electrical Engineering","Accounting","Nursing","Education","Pharmacy"];
const DEPTS = ["Technology","Business","Engineering","Medicine","Law","Science","Arts","Education"];

const SC = {
  active:"bg-emerald-50 text-emerald-700 border border-emerald-200",
  pending:"bg-amber-50 text-amber-700 border border-amber-200",
  reviewing:"bg-blue-50 text-blue-700 border border-blue-200",
  accepted:"bg-teal-50 text-teal-700 border border-teal-200",
  rejected:"bg-red-50 text-red-700 border border-red-200",
  graduated:"bg-purple-50 text-purple-700 border border-purple-200",
  withdrawn:"bg-gray-100 text-gray-600 border border-gray-200",
  paid:"bg-emerald-50 text-emerald-700 border border-emerald-200",
  overdue:"bg-red-50 text-red-700 border border-red-200",
  borrowed:"bg-blue-50 text-blue-700 border border-blue-200",
  returned:"bg-gray-100 text-gray-600 border border-gray-200",
  upcoming:"bg-blue-50 text-blue-700 border border-blue-200",
  scheduled:"bg-amber-50 text-amber-700 border border-amber-200",
  completed:"bg-emerald-50 text-emerald-700 border border-emerald-200",
};

const GC = { "A":"text-emerald-600","A-":"text-emerald-500","B+":"text-blue-600","B":"text-blue-500","B-":"text-sky-500","C+":"text-amber-600","C":"text-amber-500","D":"text-orange-500","F":"text-red-500" };

// ════════════════════════════════════════════════════════════════
// UI PRIMITIVES
// ════════════════════════════════════════════════════════════════
const Badge = ({ s, label }) => (
  <span className={`inline-flex items-center px-2 py-0.5 rounded-md text-xs font-semibold ${SC[s] || "bg-gray-100 text-gray-600"}`}>
    {label || (s?.charAt(0).toUpperCase() + s?.slice(1))}
  </span>
);

const Btn = ({ children, v = "pri", sz = "md", ic: IC, onClick, disabled, type }) => {
  const vs = { pri:"bg-[#0f2044] text-white hover:bg-[#162c5a]", gold:"bg-[#c9a84c] text-white hover:bg-[#b8963e]", sec:"bg-gray-100 text-gray-700 hover:bg-gray-200", dan:"bg-red-500 text-white hover:bg-red-600", out:"border border-gray-200 text-gray-600 hover:bg-gray-50 bg-white", suc:"bg-emerald-500 text-white hover:bg-emerald-600" };
  const ss = { sm:"px-3 py-1.5 text-xs gap-1.5", md:"px-4 py-2 text-sm gap-2", lg:"px-5 py-2.5 text-sm gap-2" };
  return (
    <button type={type} onClick={onClick} disabled={disabled}
      className={`inline-flex items-center rounded-lg font-semibold transition-all disabled:opacity-50 ${vs[v]} ${ss[sz]}`}>
      {IC && <IC size={sz === "sm" ? 12 : 14} />}
      {children}
    </button>
  );
};

const Input = ({ label, className = "", ...p }) => (
  <div className={className}>
    {label && <label className="block text-xs font-semibold text-gray-600 mb-1.5 uppercase tracking-wide">{label}</label>}
    <input className="w-full border border-gray-200 rounded-xl px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#0f2044]/30 focus:border-[#0f2044]" {...p} />
  </div>
);

const Sel = ({ label, className = "", children, ...p }) => (
  <div className={className}>
    {label && <label className="block text-xs font-semibold text-gray-600 mb-1.5 uppercase tracking-wide">{label}</label>}
    <select className="w-full border border-gray-200 rounded-xl px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#0f2044]/30 focus:border-[#0f2044] bg-white" {...p}>{children}</select>
  </div>
);

const Textarea = ({ label, className = "", ...p }) => (
  <div className={className}>
    {label && <label className="block text-xs font-semibold text-gray-600 mb-1.5 uppercase tracking-wide">{label}</label>}
    <textarea className="w-full border border-gray-200 rounded-xl px-3.5 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#0f2044]/30 focus:border-[#0f2044] resize-none" rows={3} {...p} />
  </div>
);

const Modal = ({ title, onClose, children, wide }) => (
  <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
    <div className={`bg-white rounded-2xl shadow-2xl ${wide ? "w-full max-w-3xl" : "w-full max-w-lg"} max-h-[90vh] flex flex-col`}>
      <div className="flex items-center justify-between p-6 border-b border-gray-100 shrink-0">
        <h3 className="text-base font-bold text-gray-900">{title}</h3>
        <button onClick={onClose} className="p-1.5 hover:bg-gray-100 rounded-lg transition-colors"><X size={18} /></button>
      </div>
      <div className="overflow-y-auto flex-1 p-6">{children}</div>
    </div>
  </div>
);

const Stat = ({ icon: Icon, label, value, sub, color, trend }) => (
  <div className="bg-white rounded-2xl p-5 shadow-sm border border-gray-100 flex items-start gap-4 hover:shadow-md transition-shadow">
    <div className={`p-3 rounded-xl ${color}`}><Icon size={20} className="text-white" /></div>
    <div className="flex-1 min-w-0">
      <p className="text-xs text-gray-500 font-medium uppercase tracking-wide">{label}</p>
      <p className="text-2xl font-bold text-gray-900 mt-0.5">{value}</p>
      {sub && <p className="text-xs text-gray-400 mt-0.5">{sub}</p>}
    </div>
    {trend != null && (
      <div className={`flex items-center gap-0.5 text-xs font-bold ${trend >= 0 ? "text-emerald-500" : "text-red-500"}`}>
        <ArrowUpRight size={13} />{trend}%
      </div>
    )}
  </div>
);

const PageHeader = ({ title, sub, action }) => (
  <div className="flex items-start justify-between mb-6">
    <div>
      <h1 className="text-xl font-bold text-gray-900">{title}</h1>
      {sub && <p className="text-sm text-gray-500 mt-0.5">{sub}</p>}
    </div>
    {action}
  </div>
);

const THead = ({ cols }) => (
  <thead>
    <tr className="bg-gray-50 border-b border-gray-100">
      {cols.map((c, i) => <th key={i} className="text-left text-xs font-semibold text-gray-500 uppercase tracking-wide px-4 py-3">{c}</th>)}
    </tr>
  </thead>
);

const Avatar = ({ name, sz = "md" }) => {
  const initials = name?.split(" ").map(n => n[0]).join("").slice(0, 2).toUpperCase();
  const colors = ["bg-blue-500","bg-purple-500","bg-emerald-500","bg-amber-500","bg-red-500","bg-indigo-500","bg-pink-500","bg-teal-500"];
  const idx = name?.charCodeAt(0) % colors.length;
  const szC = { sm:"w-7 h-7 text-xs", md:"w-9 h-9 text-sm", lg:"w-14 h-14 text-lg", xl:"w-20 h-20 text-2xl" };
  return <div className={`${szC[sz]} ${colors[idx]} rounded-full flex items-center justify-center text-white font-bold flex-shrink-0`}>{initials}</div>;
};

// ════════════════════════════════════════════════════════════════
// DASHBOARD
// ════════════════════════════════════════════════════════════════
function Dashboard({ db, setMod }) {
  const activeStudents = db.students.filter(s => s.status === "active").length;
  const pendingApps = db.applications.filter(a => a.status === "pending" || a.status === "reviewing").length;
  const totalRevenue = db.payments.filter(p => p.status === "paid").reduce((s, p) => s + p.amount, 0);
  const overduePayments = db.payments.filter(p => p.status === "overdue").length;
  const borrowedBooks = db.borrows.filter(b => b.status === "borrowed" || b.status === "overdue").length;
  const upcomingExams = db.exams.filter(e => e.status === "upcoming").length;

  const recentApps = [...db.applications].sort((a, b) => new Date(b.date) - new Date(a.date)).slice(0, 4);
  const overdueItems = db.payments.filter(p => p.status === "overdue");

  return (
    <div className="space-y-6">
      {/* Welcome Banner */}
      <div className="rounded-2xl p-6 text-white relative overflow-hidden" style={{ background: "linear-gradient(135deg, #0f2044 0%, #1a3a6e 60%, #c9a84c 100%)" }}>
        <div className="absolute inset-0 opacity-10" style={{ backgroundImage: "radial-gradient(circle at 70% 50%, white 1px, transparent 1px)", backgroundSize: "30px 30px" }} />
        <div className="relative">
          <div className="flex items-center gap-3 mb-1">
            <GraduationCap size={28} />
            <span className="text-lg font-bold tracking-wide">BMI UNIVERSITY</span>
          </div>
          <p className="text-white/70 text-sm">Administration Dashboard — Academic Year 2024</p>
          <div className="flex gap-6 mt-4">
            <div><p className="text-white/60 text-xs">Founded</p><p className="font-bold">2005</p></div>
            <div><p className="text-white/60 text-xs">Campus</p><p className="font-bold">Nairobi, Kenya</p></div>
            <div><p className="text-white/60 text-xs">Accreditation</p><p className="font-bold">CUE Kenya</p></div>
          </div>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-2 lg:grid-cols-3 gap-4">
        <Stat icon={Users} label="Active Students" value={activeStudents} sub={`${db.students.filter(s=>s.status==="graduated").length} graduated`} color="bg-blue-500" trend={8} />
        <Stat icon={ClipboardList} label="Pending Applications" value={pendingApps} sub="Awaiting review" color="bg-amber-500" />
        <Stat icon={BookOpen} label="Active Courses" value={db.courses.length} sub="This semester" color="bg-purple-500" />
        <Stat icon={DollarSign} label="Revenue Collected" value={`KES ${(totalRevenue/1000).toFixed(0)}K`} sub="This semester" color="bg-emerald-500" trend={12} />
        <Stat icon={AlertCircle} label="Overdue Payments" value={overduePayments} sub="Require attention" color="bg-red-500" />
        <Stat icon={Library} label="Books Borrowed" value={borrowedBooks} sub={`${upcomingExams} exams upcoming`} color="bg-indigo-500" />
      </div>

      {/* Two-column lower section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Applications */}
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm">
          <div className="flex items-center justify-between p-5 border-b border-gray-50">
            <h3 className="font-bold text-gray-900 text-sm">Recent Applications</h3>
            <button onClick={() => setMod("admissions")} className="text-xs text-[#c9a84c] font-semibold hover:underline">View all</button>
          </div>
          <div className="divide-y divide-gray-50">
            {recentApps.map(a => (
              <div key={a.id} className="flex items-center gap-3 px-5 py-3.5">
                <Avatar name={a.name} sz="sm" />
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-semibold text-gray-900 truncate">{a.name}</p>
                  <p className="text-xs text-gray-400">{a.program}</p>
                </div>
                <Badge s={a.status} />
              </div>
            ))}
          </div>
        </div>

        {/* Quick Actions + Overdue */}
        <div className="space-y-4">
          <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
            <h3 className="font-bold text-gray-900 text-sm mb-4">Quick Actions</h3>
            <div className="grid grid-cols-2 gap-3">
              {[
                { label:"New Application", mod:"admissions", icon:ClipboardList, color:"bg-amber-50 text-amber-700 border-amber-200" },
                { label:"Register Student", mod:"students", icon:UserCheck, color:"bg-blue-50 text-blue-700 border-blue-200" },
                { label:"Record Payment", mod:"finance", icon:CreditCard, color:"bg-emerald-50 text-emerald-700 border-emerald-200" },
                { label:"Issue Book", mod:"library", icon:BookMarked, color:"bg-purple-50 text-purple-700 border-purple-200" },
                { label:"Schedule Exam", mod:"exams", icon:Calendar, color:"bg-red-50 text-red-700 border-red-200" },
                { label:"Print Transcript", mod:"transcripts", icon:FileText, color:"bg-indigo-50 text-indigo-700 border-indigo-200" },
              ].map(q => (
                <button key={q.label} onClick={() => setMod(q.mod)}
                  className={`flex items-center gap-2 p-3 rounded-xl border text-xs font-semibold hover:opacity-80 transition-opacity ${q.color}`}>
                  <q.icon size={14} />{q.label}
                </button>
              ))}
            </div>
          </div>

          {overdueItems.length > 0 && (
            <div className="bg-red-50 rounded-2xl border border-red-100 p-5">
              <div className="flex items-center gap-2 mb-3">
                <AlertTriangle size={16} className="text-red-500" />
                <h3 className="font-bold text-red-700 text-sm">Overdue Payments</h3>
              </div>
              {overdueItems.map(p => (
                <div key={p.id} className="flex items-center justify-between py-1.5">
                  <p className="text-xs font-medium text-gray-700">{p.sname}</p>
                  <p className="text-xs font-bold text-red-600">KES {p.amount.toLocaleString()}</p>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Lifecycle Pipeline */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5">
        <h3 className="font-bold text-gray-900 text-sm mb-4">Student Lifecycle Pipeline</h3>
        <div className="flex items-center gap-1 overflow-x-auto pb-2">
          {[
            { label:"Applicants", count: db.applications.length, color:"bg-amber-100 text-amber-700" },
            { label:"Accepted", count: db.applications.filter(a=>a.status==="accepted").length, color:"bg-teal-100 text-teal-700" },
            { label:"Enrolled", count: db.students.filter(s=>s.status==="active"||s.status==="enrolled").length, color:"bg-blue-100 text-blue-700" },
            { label:"Active", count: db.students.filter(s=>s.status==="active").length, color:"bg-blue-200 text-blue-800" },
            { label:"Graduated", count: db.students.filter(s=>s.status==="graduated").length, color:"bg-purple-100 text-purple-700" },
          ].map((stage, i) => (
            <div key={stage.label} className="flex items-center gap-1 flex-shrink-0">
              <div className={`px-4 py-3 rounded-xl text-center ${stage.color}`}>
                <p className="text-xl font-bold">{stage.count}</p>
                <p className="text-xs font-medium mt-0.5">{stage.label}</p>
              </div>
              {i < 4 && <ChevronRight size={16} className="text-gray-300 flex-shrink-0" />}
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// ADMISSIONS MODULE
// ════════════════════════════════════════════════════════════════
function Admissions({ db, setDb, notify }) {
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");
  const [modal, setModal] = useState(null);
  const [selected, setSelected] = useState(null);
  const [form, setForm] = useState({});

  const apps = db.applications.filter(a => {
    const m = `${a.name} ${a.program} ${a.appNo}`.toLowerCase().includes(search.toLowerCase());
    return m && (filter === "all" || a.status === filter);
  });

  const openNew = () => { setForm({ name:"",email:"",phone:"",dob:"",gender:"Male",program:PROGRAMS[0],school:"",grade:"",nationality:"Kenyan",notes:"" }); setModal("new"); };
  const openView = (a) => { setSelected(a); setModal("view"); };

  const saveNew = () => {
    const newApp = { ...form, id:`a${Date.now()}`, appNo:`APP/2024/${String(db.applications.length+1).padStart(3,"0")}`, date: new Date().toISOString().split("T")[0], status:"pending" };
    setDb(d => ({ ...d, applications: [...d.applications, newApp] }));
    notify("Application submitted successfully", "success");
    setModal(null);
  };

  const updateStatus = (id, status) => {
    setDb(d => ({ ...d, applications: d.applications.map(a => a.id === id ? { ...a, status } : a) }));
    notify(`Application ${status}`, "success");
    setModal(null);
  };

  const enrollStudent = (app) => {
    const newStudent = {
      id: `s${Date.now()}`, sid: `BMI/2024/${app.program.substring(0,2).toUpperCase()}/${String(db.students.length+1).padStart(3,"0")}`,
      name: app.name, email: app.email.replace("@gmail.com","@student.bmi.ac.ke"), phone: app.phone,
      dob: app.dob, gender: app.gender, address: "", program: app.program, dept: "General",
      year: 1, sem: 1, status: "active", gpa: 0, admitted: new Date().toISOString().split("T")[0],
      nationality: app.nationality, guardian: "", gPhone: ""
    };
    setDb(d => ({
      ...d,
      students: [...d.students, newStudent],
      applications: d.applications.map(a => a.id === app.id ? { ...a, status:"enrolled" } : a)
    }));
    notify(`${app.name} enrolled as ${newStudent.sid}`, "success");
    setModal(null);
  };

  return (
    <div>
      <PageHeader title="Admissions" sub={`${db.applications.length} total applications this cycle`}
        action={<Btn ic={Plus} onClick={openNew}>New Application</Btn>} />

      {/* Stats row */}
      <div className="grid grid-cols-4 gap-3 mb-6">
        {[["pending","Pending","bg-amber-50 text-amber-700"],["reviewing","Reviewing","bg-blue-50 text-blue-700"],["accepted","Accepted","bg-teal-50 text-teal-700"],["rejected","Rejected","bg-red-50 text-red-700"]].map(([s,l,c]) => (
          <button key={s} onClick={() => setFilter(filter===s?"all":s)}
            className={`rounded-xl p-3 border text-center transition-all ${filter===s?"ring-2 ring-[#0f2044]":""} ${c}`}>
            <p className="text-xl font-bold">{db.applications.filter(a=>a.status===s).length}</p>
            <p className="text-xs font-semibold mt-0.5">{l}</p>
          </button>
        ))}
      </div>

      {/* Search */}
      <div className="relative mb-4">
        <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
        <input value={search} onChange={e => setSearch(e.target.value)} placeholder="Search applicants..."
          className="w-full pl-9 pr-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:outline-none focus:ring-2 focus:ring-[#0f2044]/30" />
      </div>

      {/* Table */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
        <table className="w-full">
          <THead cols={["Applicant","Program","School","Grade","Applied","Status","Actions"]} />
          <tbody className="divide-y divide-gray-50">
            {apps.map(a => (
              <tr key={a.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2.5">
                    <Avatar name={a.name} sz="sm" />
                    <div>
                      <p className="text-sm font-semibold text-gray-900">{a.name}</p>
                      <p className="text-xs text-gray-400">{a.appNo}</p>
                    </div>
                  </div>
                </td>
                <td className="px-4 py-3 text-sm text-gray-700">{a.program}</td>
                <td className="px-4 py-3 text-sm text-gray-700">{a.school}</td>
                <td className="px-4 py-3"><span className="font-bold text-sm">{a.grade}</span></td>
                <td className="px-4 py-3 text-xs text-gray-500">{a.date}</td>
                <td className="px-4 py-3"><Badge s={a.status} /></td>
                <td className="px-4 py-3">
                  <div className="flex gap-1">
                    <button onClick={() => openView(a)} className="p-1.5 hover:bg-gray-100 rounded-lg"><Eye size={14} className="text-gray-500" /></button>
                    {a.status === "pending" && <button onClick={() => updateStatus(a.id,"reviewing")} className="p-1.5 hover:bg-blue-50 rounded-lg"><RefreshCw size={14} className="text-blue-500" /></button>}
                    {a.status === "reviewing" && <button onClick={() => updateStatus(a.id,"accepted")} className="p-1.5 hover:bg-teal-50 rounded-lg"><CheckCircle size={14} className="text-teal-500" /></button>}
                    {a.status === "reviewing" && <button onClick={() => updateStatus(a.id,"rejected")} className="p-1.5 hover:bg-red-50 rounded-lg"><XCircle size={14} className="text-red-500" /></button>}
                    {a.status === "accepted" && <button onClick={() => enrollStudent(a)} className="px-2 py-1 bg-[#0f2044] text-white rounded-lg text-xs font-semibold hover:bg-[#1a3260]">Enroll</button>}
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {apps.length === 0 && <div className="text-center py-10 text-gray-400 text-sm">No applications found</div>}
      </div>

      {/* New Application Modal */}
      {modal === "new" && (
        <Modal title="New Application" onClose={() => setModal(null)} wide>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Full Name" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} className="col-span-2" />
            <Input label="Email" type="email" value={form.email} onChange={e=>setForm({...form,email:e.target.value})} />
            <Input label="Phone" value={form.phone} onChange={e=>setForm({...form,phone:e.target.value})} />
            <Input label="Date of Birth" type="date" value={form.dob} onChange={e=>setForm({...form,dob:e.target.value})} />
            <Sel label="Gender" value={form.gender} onChange={e=>setForm({...form,gender:e.target.value})}>
              <option>Male</option><option>Female</option><option>Other</option>
            </Sel>
            <Sel label="Program" value={form.program} onChange={e=>setForm({...form,program:e.target.value})} className="col-span-2">
              {PROGRAMS.map(p=><option key={p}>{p}</option>)}
            </Sel>
            <Input label="High School" value={form.school} onChange={e=>setForm({...form,school:e.target.value})} />
            <Sel label="KCSE Grade" value={form.grade} onChange={e=>setForm({...form,grade:e.target.value})}>
              {["A","A-","B+","B","B-","C+","C"].map(g=><option key={g}>{g}</option>)}
            </Sel>
            <Textarea label="Notes" value={form.notes} onChange={e=>setForm({...form,notes:e.target.value})} className="col-span-2" />
          </div>
          <div className="flex justify-end gap-3 mt-6">
            <Btn v="sec" onClick={() => setModal(null)}>Cancel</Btn>
            <Btn onClick={saveNew} disabled={!form.name||!form.email}>Submit Application</Btn>
          </div>
        </Modal>
      )}

      {/* View Application Modal */}
      {modal === "view" && selected && (
        <Modal title={`Application — ${selected.appNo}`} onClose={() => setModal(null)} wide>
          <div className="flex items-start gap-5 mb-6">
            <Avatar name={selected.name} sz="lg" />
            <div>
              <h2 className="text-xl font-bold text-gray-900">{selected.name}</h2>
              <p className="text-gray-500 text-sm">{selected.email}</p>
              <Badge s={selected.status} />
            </div>
          </div>
          <div className="grid grid-cols-2 gap-4 text-sm">
            {[["Phone",selected.phone],["Date of Birth",selected.dob],["Gender",selected.gender],["Nationality",selected.nationality],["Program Applied",selected.program],["High School",selected.school],["KCSE Grade",selected.grade],["Applied Date",selected.date]].map(([l,v]) => (
              <div key={l}><p className="text-xs text-gray-400 font-semibold uppercase">{l}</p><p className="font-medium text-gray-800 mt-0.5">{v || "—"}</p></div>
            ))}
            {selected.notes && <div className="col-span-2"><p className="text-xs text-gray-400 font-semibold uppercase">Notes</p><p className="font-medium text-gray-800 mt-0.5">{selected.notes}</p></div>}
          </div>
          <div className="flex gap-3 mt-6 flex-wrap">
            {selected.status==="pending" && <Btn v="sec" ic={RefreshCw} onClick={()=>updateStatus(selected.id,"reviewing")}>Move to Review</Btn>}
            {selected.status==="reviewing" && <Btn v="suc" ic={CheckCircle} onClick={()=>updateStatus(selected.id,"accepted")}>Accept</Btn>}
            {selected.status==="reviewing" && <Btn v="dan" ic={XCircle} onClick={()=>updateStatus(selected.id,"rejected")}>Reject</Btn>}
            {selected.status==="accepted" && <Btn ic={UserCheck} onClick={()=>enrollStudent(selected)}>Enroll as Student</Btn>}
          </div>
        </Modal>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// STUDENTS MODULE
// ════════════════════════════════════════════════════════════════
function Students({ db, setDb, notify }) {
  const [search, setSearch] = useState("");
  const [filter, setFilter] = useState("all");
  const [modal, setModal] = useState(null);
  const [selected, setSelected] = useState(null);

  const students = db.students.filter(s => {
    const m = `${s.name} ${s.sid} ${s.program}`.toLowerCase().includes(search.toLowerCase());
    return m && (filter === "all" || s.status === filter || s.dept.toLowerCase() === filter.toLowerCase());
  });

  const openProfile = (s) => { setSelected(s); setModal("profile"); };

  const updateStatus = (id, status) => {
    setDb(d => ({ ...d, students: d.students.map(s => s.id === id ? { ...s, status } : s) }));
    notify("Student status updated", "success");
  };

  const getStudentGrades = (sid) => db.grades.filter(g => g.sid === sid);
  const getStudentPayments = (sid) => db.payments.filter(p => p.sid === sid);

  const gpaColor = (g) => g >= 3.5 ? "text-emerald-600" : g >= 3.0 ? "text-blue-600" : g >= 2.0 ? "text-amber-600" : "text-red-600";

  return (
    <div>
      <PageHeader title="Student Registry" sub={`${db.students.filter(s=>s.status==="active").length} active students enrolled`} />

      {/* Filters */}
      <div className="flex gap-2 mb-4 flex-wrap">
        {["all","active","graduated","withdrawn"].map(f => (
          <button key={f} onClick={()=>setFilter(f)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all ${filter===f?"bg-[#0f2044] text-white":"bg-gray-100 text-gray-600 hover:bg-gray-200"}`}>
            {f.charAt(0).toUpperCase()+f.slice(1)}
          </button>
        ))}
        <div className="flex-1" />
        <div className="relative">
          <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
          <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search students..."
            className="pl-8 pr-4 py-1.5 border border-gray-200 rounded-lg text-sm focus:outline-none focus:ring-2 focus:ring-[#0f2044]/30" />
        </div>
      </div>

      {/* Table */}
      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
        <table className="w-full">
          <THead cols={["Student","Program","Year","GPA","Status","Balance","Actions"]} />
          <tbody className="divide-y divide-gray-50">
            {students.map(s => {
              const balance = db.payments.filter(p=>p.sid===s.id&&p.status!=="paid").reduce((a,p)=>a+p.amount,0);
              return (
                <tr key={s.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2.5">
                      <Avatar name={s.name} sz="sm" />
                      <div>
                        <p className="text-sm font-semibold text-gray-900">{s.name}</p>
                        <p className="text-xs text-gray-400 font-mono">{s.sid}</p>
                      </div>
                    </div>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-700">{s.program}</td>
                  <td className="px-4 py-3 text-sm text-gray-700">Year {s.year} Sem {s.sem}</td>
                  <td className="px-4 py-3"><span className={`font-bold text-sm ${gpaColor(s.gpa)}`}>{s.gpa.toFixed(2)}</span></td>
                  <td className="px-4 py-3"><Badge s={s.status} /></td>
                  <td className="px-4 py-3">
                    {balance > 0 ? <span className="text-xs font-bold text-red-600">KES {balance.toLocaleString()}</span>
                      : <span className="text-xs font-bold text-emerald-600">Clear</span>}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex gap-1">
                      <button onClick={()=>openProfile(s)} className="p-1.5 hover:bg-gray-100 rounded-lg"><Eye size={14} className="text-gray-500" /></button>
                      {s.status==="active" && <button onClick={()=>updateStatus(s.id,"withdrawn")} className="p-1.5 hover:bg-red-50 rounded-lg" title="Withdraw"><XCircle size={14} className="text-red-400" /></button>}
                      {s.status==="active" && s.year>=4 && <button onClick={()=>updateStatus(s.id,"graduated")} className="p-1.5 hover:bg-purple-50 rounded-lg" title="Graduate"><Award size={14} className="text-purple-500" /></button>}
                    </div>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
        {students.length===0 && <div className="text-center py-10 text-gray-400 text-sm">No students found</div>}
      </div>

      {/* Student Profile Modal */}
      {modal==="profile" && selected && (
        <Modal title="Student Profile" onClose={()=>setModal(null)} wide>
          <div className="flex items-start gap-5 mb-6 pb-5 border-b border-gray-100">
            <Avatar name={selected.name} sz="xl" />
            <div className="flex-1">
              <h2 className="text-xl font-bold text-gray-900">{selected.name}</h2>
              <p className="text-sm font-mono text-[#c9a84c] font-bold">{selected.sid}</p>
              <p className="text-sm text-gray-500">{selected.program} · Year {selected.year}, Semester {selected.sem}</p>
              <div className="flex items-center gap-3 mt-2">
                <Badge s={selected.status} />
                <span className={`text-sm font-bold ${selected.gpa>=3.5?"text-emerald-600":selected.gpa>=3.0?"text-blue-600":"text-amber-600"}`}>GPA: {selected.gpa.toFixed(2)}</span>
              </div>
            </div>
          </div>
          <div className="grid grid-cols-2 gap-3 mb-5 text-sm">
            {[[Mail,selected.email],[Phone,selected.phone],[MapPin,selected.address],[Globe,selected.nationality]].map(([Icon,v],i)=>(
              <div key={i} className="flex items-center gap-2 text-gray-600">
                <Icon size={14} className="text-gray-400 flex-shrink-0" />
                <span className="text-xs truncate">{v||"—"}</span>
              </div>
            ))}
          </div>
          {/* Grades summary */}
          <div className="mb-4">
            <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wide mb-2">Recent Grades</h4>
            <div className="space-y-1.5">
              {getStudentGrades(selected.id).length === 0 
                ? <p className="text-xs text-gray-400 italic">No grades recorded yet</p>
                : getStudentGrades(selected.id).map(g => (
                  <div key={g.id} className="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2">
                    <span className="text-xs font-semibold text-gray-700">{g.code} — {g.name}</span>
                    <span className={`text-sm font-bold ${GC[g.grade]||"text-gray-600"}`}>{g.grade}</span>
                  </div>
              ))}
            </div>
          </div>
          {/* Payment summary */}
          <div>
            <h4 className="text-xs font-bold text-gray-500 uppercase tracking-wide mb-2">Fee Summary</h4>
            <div className="space-y-1.5">
              {getStudentPayments(selected.id).length === 0
                ? <p className="text-xs text-gray-400 italic">No payment records</p>
                : getStudentPayments(selected.id).map(p => (
                  <div key={p.id} className="flex items-center justify-between bg-gray-50 rounded-lg px-3 py-2">
                    <span className="text-xs font-semibold text-gray-700">{p.type} — {p.semester}</span>
                    <div className="flex items-center gap-2">
                      <span className="text-xs font-bold">KES {p.amount.toLocaleString()}</span>
                      <Badge s={p.status} />
                    </div>
                  </div>
              ))}
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// COURSES MODULE
// ════════════════════════════════════════════════════════════════
function Courses({ db, setDb, notify }) {
  const [search, setSearch] = useState("");
  const [modal, setModal] = useState(null);
  const [selected, setSelected] = useState(null);
  const [form, setForm] = useState({});

  const courses = db.courses.filter(c =>
    `${c.code} ${c.name} ${c.faculty} ${c.dept}`.toLowerCase().includes(search.toLowerCase()));

  const openNew = () => {
    setForm({ code:"",name:"",dept:DEPTS[0],credits:3,faculty:"",sem:1,year:2024,max:40,schedule:"",room:"",desc:"" });
    setModal("new");
  };

  const saveCourse = () => {
    const nc = { ...form, id:`c${Date.now()}`, enrolled:[], credits:+form.credits, max:+form.max, sem:+form.sem, year:+form.year };
    setDb(d => ({ ...d, courses: [...d.courses, nc] }));
    notify("Course created successfully", "success");
    setModal(null);
  };

  const deleteCourse = (id) => {
    setDb(d => ({ ...d, courses: d.courses.filter(c => c.id !== id) }));
    notify("Course removed", "info");
  };

  return (
    <div>
      <PageHeader title="Course Catalogue" sub={`${db.courses.length} courses across ${new Set(db.courses.map(c=>c.dept)).size} departments`}
        action={<Btn ic={Plus} onClick={openNew}>New Course</Btn>} />

      <div className="relative mb-4">
        <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
        <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search courses..."
          className="w-full pl-8 pr-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:outline-none" />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {courses.map(c => (
          <div key={c.id} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5 hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between mb-3">
              <div>
                <div className="flex items-center gap-2 mb-1">
                  <span className="text-xs font-bold font-mono bg-[#0f2044] text-white px-2 py-0.5 rounded">{c.code}</span>
                  <span className="text-xs text-gray-400">{c.dept}</span>
                </div>
                <h3 className="font-bold text-gray-900">{c.name}</h3>
              </div>
              <div className="flex gap-1">
                <button onClick={()=>{setSelected(c);setModal("view")}} className="p-1.5 hover:bg-gray-100 rounded-lg"><Eye size={14} className="text-gray-500" /></button>
                <button onClick={()=>deleteCourse(c.id)} className="p-1.5 hover:bg-red-50 rounded-lg"><Trash2 size={14} className="text-red-400" /></button>
              </div>
            </div>
            <p className="text-xs text-gray-500 mb-3">{c.desc}</p>
            <div className="flex items-center gap-4 text-xs text-gray-600 flex-wrap">
              <span className="flex items-center gap-1"><User size={11}/>{c.faculty}</span>
              <span className="flex items-center gap-1"><Clock size={11}/>{c.schedule}</span>
              <span className="flex items-center gap-1"><MapPin size={11}/>{c.room}</span>
            </div>
            <div className="flex items-center justify-between mt-3 pt-3 border-t border-gray-50">
              <span className="text-xs text-gray-500">{c.enrolled.length}/{c.max} enrolled</span>
              <div className="flex gap-2">
                <span className="text-xs bg-purple-50 text-purple-700 px-2 py-0.5 rounded font-semibold">{c.credits} credits</span>
                <span className="text-xs bg-blue-50 text-blue-700 px-2 py-0.5 rounded font-semibold">Sem {c.sem}/{c.year}</span>
              </div>
            </div>
            {/* Enrollment bar */}
            <div className="mt-2 h-1.5 bg-gray-100 rounded-full overflow-hidden">
              <div className="h-full bg-[#c9a84c] rounded-full" style={{width:`${Math.min((c.enrolled.length/c.max)*100,100)}%`}}/>
            </div>
          </div>
        ))}
      </div>

      {/* New Course Modal */}
      {modal==="new" && (
        <Modal title="New Course" onClose={()=>setModal(null)} wide>
          <div className="grid grid-cols-2 gap-4">
            <Input label="Course Code" value={form.code} onChange={e=>setForm({...form,code:e.target.value})} placeholder="e.g. CS301" />
            <Sel label="Department" value={form.dept} onChange={e=>setForm({...form,dept:e.target.value})}>
              {DEPTS.map(d=><option key={d}>{d}</option>)}
            </Sel>
            <Input label="Course Name" value={form.name} onChange={e=>setForm({...form,name:e.target.value})} className="col-span-2" />
            <Input label="Faculty Name" value={form.faculty} onChange={e=>setForm({...form,faculty:e.target.value})} className="col-span-2" />
            <Input label="Credits" type="number" value={form.credits} onChange={e=>setForm({...form,credits:e.target.value})} />
            <Input label="Max Students" type="number" value={form.max} onChange={e=>setForm({...form,max:e.target.value})} />
            <Input label="Schedule" value={form.schedule} onChange={e=>setForm({...form,schedule:e.target.value})} placeholder="e.g. Mon/Wed 10:00-12:00" />
            <Input label="Room/Venue" value={form.room} onChange={e=>setForm({...form,room:e.target.value})} />
            <Textarea label="Description" value={form.desc} onChange={e=>setForm({...form,desc:e.target.value})} className="col-span-2" />
          </div>
          <div className="flex justify-end gap-3 mt-6">
            <Btn v="sec" onClick={()=>setModal(null)}>Cancel</Btn>
            <Btn onClick={saveCourse} disabled={!form.code||!form.name}>Create Course</Btn>
          </div>
        </Modal>
      )}

      {/* View Course Details */}
      {modal==="view" && selected && (
        <Modal title={`${selected.code} — ${selected.name}`} onClose={()=>setModal(null)} wide>
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-3 text-sm">
              {[["Faculty",selected.faculty],["Department",selected.dept],["Credits",selected.credits],["Schedule",selected.schedule],["Room",selected.room],["Semester",`${selected.sem}/${selected.year}`]].map(([l,v])=>(
                <div key={l}><p className="text-xs text-gray-400 uppercase font-semibold">{l}</p><p className="font-medium mt-0.5">{v}</p></div>
              ))}
            </div>
            <div>
              <p className="text-xs text-gray-400 uppercase font-semibold mb-2">Enrolled Students ({selected.enrolled.length})</p>
              {selected.enrolled.length===0 ? <p className="text-sm text-gray-400 italic">No students enrolled</p>
                : db.students.filter(s=>selected.enrolled.includes(s.id)).map(s=>(
                  <div key={s.id} className="flex items-center gap-2.5 py-2 border-b border-gray-50 last:border-0">
                    <Avatar name={s.name} sz="sm" />
                    <div>
                      <p className="text-sm font-semibold">{s.name}</p>
                      <p className="text-xs text-gray-400 font-mono">{s.sid}</p>
                    </div>
                  </div>
              ))}
            </div>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// FINANCE MODULE
// ════════════════════════════════════════════════════════════════
function Finance({ db, setDb, notify }) {
  const [tab, setTab] = useState("payments");
  const [modal, setModal] = useState(null);
  const [form, setForm] = useState({});
  const [search, setSearch] = useState("");

  const payments = db.payments.filter(p =>
    `${p.sname} ${p.ref} ${p.type}`.toLowerCase().includes(search.toLowerCase()));

  const totalPaid = db.payments.filter(p=>p.status==="paid").reduce((a,p)=>a+p.amount,0);
  const totalPending = db.payments.filter(p=>p.status==="pending").reduce((a,p)=>a+p.amount,0);
  const totalOverdue = db.payments.filter(p=>p.status==="overdue").reduce((a,p)=>a+p.amount,0);

  const savePayment = () => {
    const student = db.students.find(s=>s.id===form.sid);
    const np = { ...form, id:`p${Date.now()}`, sname:student?.name||"", ref:`PAY-${Date.now()}`, amount:+form.amount, status:"pending", paid:null };
    setDb(d=>({...d,payments:[...d.payments,np]}));
    notify("Payment record created","success");
    setModal(null);
  };

  const markPaid = (id) => {
    setDb(d=>({...d,payments:d.payments.map(p=>p.id===id?{...p,status:"paid",paid:new Date().toISOString().split("T")[0]}:p)}));
    notify("Payment marked as paid","success");
  };

  return (
    <div>
      <PageHeader title="Finance & Fees" sub="Manage student payments, invoices, and financial records"
        action={<Btn ic={Plus} onClick={()=>{setForm({sid:db.students[0]?.id||"",type:"Tuition",amount:"",semester:"S1 2024",due:""});setModal("new")}}>Record Payment</Btn>} />

      {/* Summary cards */}
      <div className="grid grid-cols-3 gap-4 mb-6">
        <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-5 text-center">
          <p className="text-xs font-bold text-emerald-600 uppercase">Collected</p>
          <p className="text-2xl font-bold text-emerald-700 mt-1">KES {(totalPaid/1000).toFixed(0)}K</p>
          <p className="text-xs text-emerald-500 mt-0.5">{db.payments.filter(p=>p.status==="paid").length} transactions</p>
        </div>
        <div className="bg-amber-50 border border-amber-200 rounded-2xl p-5 text-center">
          <p className="text-xs font-bold text-amber-600 uppercase">Pending</p>
          <p className="text-2xl font-bold text-amber-700 mt-1">KES {(totalPending/1000).toFixed(0)}K</p>
          <p className="text-xs text-amber-500 mt-0.5">{db.payments.filter(p=>p.status==="pending").length} awaiting</p>
        </div>
        <div className="bg-red-50 border border-red-200 rounded-2xl p-5 text-center">
          <p className="text-xs font-bold text-red-600 uppercase">Overdue</p>
          <p className="text-2xl font-bold text-red-700 mt-1">KES {(totalOverdue/1000).toFixed(0)}K</p>
          <p className="text-xs text-red-500 mt-0.5">{db.payments.filter(p=>p.status==="overdue").length} overdue</p>
        </div>
      </div>

      <div className="relative mb-4">
        <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
        <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search payments..."
          className="w-full pl-8 pr-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:outline-none" />
      </div>

      <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
        <table className="w-full">
          <THead cols={["Reference","Student","Type","Semester","Amount","Due Date","Status","Action"]} />
          <tbody className="divide-y divide-gray-50">
            {payments.map(p=>(
              <tr key={p.id} className="hover:bg-gray-50">
                <td className="px-4 py-3 text-xs font-mono text-gray-500">{p.ref}</td>
                <td className="px-4 py-3">
                  <div className="flex items-center gap-2">
                    <Avatar name={p.sname} sz="sm" />
                    <span className="text-sm font-semibold">{p.sname}</span>
                  </div>
                </td>
                <td className="px-4 py-3 text-sm text-gray-700">{p.type}</td>
                <td className="px-4 py-3 text-sm text-gray-700">{p.semester}</td>
                <td className="px-4 py-3 text-sm font-bold text-gray-900">KES {p.amount.toLocaleString()}</td>
                <td className="px-4 py-3 text-xs text-gray-500">{p.due}</td>
                <td className="px-4 py-3"><Badge s={p.status} /></td>
                <td className="px-4 py-3">
                  {p.status!=="paid" && (
                    <Btn v="suc" sz="sm" ic={CheckCircle} onClick={()=>markPaid(p.id)}>Mark Paid</Btn>
                  )}
                  {p.status==="paid" && <span className="text-xs text-gray-400">{p.paid}</span>}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {payments.length===0&&<div className="text-center py-10 text-gray-400 text-sm">No payments found</div>}
      </div>

      {modal==="new" && (
        <Modal title="Record Payment" onClose={()=>setModal(null)}>
          <div className="space-y-4">
            <Sel label="Student" value={form.sid} onChange={e=>setForm({...form,sid:e.target.value})}>
              {db.students.filter(s=>s.status==="active").map(s=><option key={s.id} value={s.id}>{s.name} ({s.sid})</option>)}
            </Sel>
            <Sel label="Payment Type" value={form.type} onChange={e=>setForm({...form,type:e.target.value})}>
              {["Tuition","Library Fee","Hostel","Examination","Registration","Other"].map(t=><option key={t}>{t}</option>)}
            </Sel>
            <Input label="Amount (KES)" type="number" value={form.amount} onChange={e=>setForm({...form,amount:e.target.value})} />
            <Input label="Semester" value={form.semester} onChange={e=>setForm({...form,semester:e.target.value})} placeholder="e.g. S1 2024" />
            <Input label="Due Date" type="date" value={form.due} onChange={e=>setForm({...form,due:e.target.value})} />
          </div>
          <div className="flex justify-end gap-3 mt-6">
            <Btn v="sec" onClick={()=>setModal(null)}>Cancel</Btn>
            <Btn onClick={savePayment} disabled={!form.sid||!form.amount}>Save Record</Btn>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// LIBRARY MODULE
// ════════════════════════════════════════════════════════════════
function LibraryModule({ db, setDb, notify }) {
  const [tab, setTab] = useState("catalog");
  const [search, setSearch] = useState("");
  const [modal, setModal] = useState(null);
  const [form, setForm] = useState({});

  const books = db.books.filter(b =>
    `${b.title} ${b.author} ${b.isbn} ${b.cat}`.toLowerCase().includes(search.toLowerCase()));

  const saveBorrow = () => {
    const book = db.books.find(b=>b.id===form.bid);
    const student = db.students.find(s=>s.id===form.sid);
    if (!book||book.avail===0) { notify("Book not available","error"); return; }
    const due = new Date(); due.setDate(due.getDate()+21);
    const nb = { id:`br${Date.now()}`,sid:form.sid,sname:student?.name||"",bid:form.bid,btitle:book?.title||"",bdate:new Date().toISOString().split("T")[0],due:due.toISOString().split("T")[0],rdate:null,status:"borrowed" };
    setDb(d=>({...d, borrows:[...d.borrows,nb], books:d.books.map(b=>b.id===form.bid?{...b,avail:b.avail-1}:b)}));
    notify(`${book.title} issued to ${student?.name}`,"success");
    setModal(null);
  };

  const returnBook = (borrow) => {
    setDb(d=>({...d,
      borrows:d.borrows.map(b=>b.id===borrow.id?{...b,status:"returned",rdate:new Date().toISOString().split("T")[0]}:b),
      books:d.books.map(b=>b.id===borrow.bid?{...b,avail:b.avail+1}:b)
    }));
    notify("Book returned successfully","success");
  };

  return (
    <div>
      <PageHeader title="Library Management" sub={`${db.books.length} titles · ${db.books.reduce((a,b)=>a+b.avail,0)} copies available`}
        action={<Btn ic={BookMarked} onClick={()=>{setForm({sid:db.students[0]?.id||"",bid:db.books[0]?.id||""});setModal("borrow")}}>Issue Book</Btn>} />

      {/* Tabs */}
      <div className="flex gap-1 mb-5 bg-gray-100 p-1 rounded-xl w-fit">
        {[["catalog","Book Catalog"],["borrows","Borrowed Books"]].map(([t,l])=>(
          <button key={t} onClick={()=>setTab(t)}
            className={`px-4 py-1.5 rounded-lg text-sm font-semibold transition-all ${tab===t?"bg-white shadow text-[#0f2044]":"text-gray-500"}`}>{l}</button>
        ))}
      </div>

      <div className="relative mb-4">
        <Search size={14} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
        <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search books, authors, ISBN..."
          className="w-full pl-8 pr-4 py-2.5 border border-gray-200 rounded-xl text-sm focus:outline-none" />
      </div>

      {tab==="catalog" && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
          {books.map(b=>(
            <div key={b.id} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4 flex gap-4">
              <div className="w-12 h-16 rounded-lg flex-shrink-0 flex items-center justify-center text-white text-xs font-bold"
                style={{background:`hsl(${b.title.charCodeAt(0)*7%360},60%,45%)`}}>
                {b.title.split(" ").map(w=>w[0]).join("").slice(0,3)}
              </div>
              <div className="flex-1 min-w-0">
                <h4 className="font-bold text-gray-900 text-sm leading-tight truncate">{b.title}</h4>
                <p className="text-xs text-gray-500 mt-0.5">{b.author}</p>
                <p className="text-xs text-gray-400 mt-0.5 font-mono">{b.isbn}</p>
                <div className="flex items-center justify-between mt-2">
                  <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded font-semibold">{b.cat}</span>
                  <span className={`text-xs font-bold ${b.avail>0?"text-emerald-600":"text-red-500"}`}>{b.avail}/{b.copies} avail.</span>
                </div>
                <p className="text-xs text-gray-400 mt-1">Shelf: {b.shelf} · {b.pub} {b.year}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {tab==="borrows" && (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
          <table className="w-full">
            <THead cols={["Student","Book","Borrowed","Due Date","Status","Action"]} />
            <tbody className="divide-y divide-gray-50">
              {db.borrows.map(br=>(
                <tr key={br.id} className="hover:bg-gray-50">
                  <td className="px-4 py-3">
                    <div className="flex items-center gap-2"><Avatar name={br.sname} sz="sm"/><span className="text-sm font-semibold">{br.sname}</span></div>
                  </td>
                  <td className="px-4 py-3 text-sm text-gray-700">{br.btitle}</td>
                  <td className="px-4 py-3 text-xs text-gray-500">{br.bdate}</td>
                  <td className="px-4 py-3 text-xs text-gray-500">{br.due}</td>
                  <td className="px-4 py-3"><Badge s={br.status}/></td>
                  <td className="px-4 py-3">
                    {br.status!=="returned" && <Btn v="sec" sz="sm" ic={RotateCcw} onClick={()=>returnBook(br)}>Return</Btn>}
                    {br.status==="returned" && <span className="text-xs text-gray-400">Returned {br.rdate}</span>}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
          {db.borrows.length===0&&<div className="text-center py-10 text-gray-400 text-sm">No borrowing records</div>}
        </div>
      )}

      {modal==="borrow" && (
        <Modal title="Issue Book to Student" onClose={()=>setModal(null)}>
          <div className="space-y-4">
            <Sel label="Student" value={form.sid} onChange={e=>setForm({...form,sid:e.target.value})}>
              {db.students.filter(s=>s.status==="active").map(s=><option key={s.id} value={s.id}>{s.name}</option>)}
            </Sel>
            <Sel label="Book" value={form.bid} onChange={e=>setForm({...form,bid:e.target.value})}>
              {db.books.filter(b=>b.avail>0).map(b=><option key={b.id} value={b.id}>{b.title} ({b.avail} avail.)</option>)}
            </Sel>
            <p className="text-xs text-gray-400">Loan period: 21 days from today</p>
          </div>
          <div className="flex justify-end gap-3 mt-6">
            <Btn v="sec" onClick={()=>setModal(null)}>Cancel</Btn>
            <Btn ic={BookMarked} onClick={saveBorrow}>Issue Book</Btn>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// EXAMS & GRADES MODULE
// ════════════════════════════════════════════════════════════════
function ExamsGrades({ db, setDb, notify }) {
  const [tab, setTab] = useState("exams");
  const [modal, setModal] = useState(null);
  const [form, setForm] = useState({});
  const [gradeForm, setGradeForm] = useState({});

  const calcGrade = (total) => {
    if(total>=70) return {grade:"A",pts:4.0};
    if(total>=65) return {grade:"A-",pts:3.7};
    if(total>=60) return {grade:"B+",pts:3.3};
    if(total>=55) return {grade:"B",pts:3.0};
    if(total>=50) return {grade:"B-",pts:2.7};
    if(total>=45) return {grade:"C+",pts:2.3};
    if(total>=40) return {grade:"C",pts:2.0};
    if(total>=35) return {grade:"D",pts:1.0};
    return {grade:"F",pts:0.0};
  };

  const saveExam = () => {
    const course = db.courses.find(c=>c.id===form.cid);
    const ne = {...form,id:`e${Date.now()}`,code:course?.code||"",cname:course?.name||"",max:+form.max,dur:+form.dur,status:"upcoming"};
    setDb(d=>({...d,exams:[...d.exams,ne]}));
    notify("Exam scheduled","success");
    setModal(null);
  };

  const saveGrade = () => {
    const course = db.courses.find(c=>c.id===gradeForm.cid);
    const cat = +gradeForm.cat;
    const exam = +gradeForm.exam;
    const total = cat + exam;
    const {grade,pts} = calcGrade(total);
    const ng = {id:`g${Date.now()}`,sid:gradeForm.sid,cid:gradeForm.cid,code:course?.code||"",name:course?.name||"",sem:gradeForm.sem||"S1/2024",cat,exam,total,grade,pts,cr:course?.credits||3};
    setDb(d=>({...d,grades:[...d.grades,ng]}));
    notify(`Grade recorded: ${grade}`,"success");
    setModal(null);
  };

  return (
    <div>
      <PageHeader title="Exams & Grades" sub="Schedule examinations and manage academic performance" />

      <div className="flex gap-1 mb-5 bg-gray-100 p-1 rounded-xl w-fit">
        {[["exams","Exam Schedule"],["grades","Grade Ledger"]].map(([t,l])=>(
          <button key={t} onClick={()=>setTab(t)}
            className={`px-4 py-1.5 rounded-lg text-sm font-semibold transition-all ${tab===t?"bg-white shadow text-[#0f2044]":"text-gray-500"}`}>{l}</button>
        ))}
        <div className="ml-2">
          {tab==="exams"&&<Btn ic={Plus} sz="sm" onClick={()=>{setForm({cid:db.courses[0]?.id||"",type:"CAT 1",date:"",time:"09:00",dur:90,venue:"",max:30});setModal("exam");}}>Schedule Exam</Btn>}
          {tab==="grades"&&<Btn ic={Plus} sz="sm" onClick={()=>{setGradeForm({sid:db.students[0]?.id||"",cid:db.courses[0]?.id||"",cat:"",exam:"",sem:"S1/2024"});setModal("grade");}}>Record Grade</Btn>}
        </div>
      </div>

      {tab==="exams" && (
        <div className="space-y-3">
          {db.exams.map(e=>(
            <div key={e.id} className="bg-white rounded-2xl border border-gray-100 shadow-sm p-5 flex items-center gap-5">
              <div className={`p-3 rounded-xl ${e.status==="upcoming"?"bg-blue-100":e.status==="completed"?"bg-emerald-100":"bg-amber-100"}`}>
                <Calendar size={20} className={e.status==="upcoming"?"text-blue-600":e.status==="completed"?"text-emerald-600":"text-amber-600"} />
              </div>
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-0.5">
                  <span className="text-xs font-bold font-mono bg-gray-100 text-gray-700 px-2 py-0.5 rounded">{e.code}</span>
                  <span className="text-xs font-bold text-gray-500">{e.type}</span>
                </div>
                <h4 className="font-bold text-gray-900">{e.cname}</h4>
                <div className="flex gap-4 mt-1 text-xs text-gray-500">
                  <span>{e.date} at {e.time}</span>
                  <span>{e.dur} mins</span>
                  <span>{e.venue}</span>
                  <span>Max: {e.max} marks</span>
                </div>
              </div>
              <Badge s={e.status} />
            </div>
          ))}
        </div>
      )}

      {tab==="grades" && (
        <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
          <table className="w-full">
            <THead cols={["Student","Course","Semester","CAT","Exam","Total","Grade","Points"]} />
            <tbody className="divide-y divide-gray-50">
              {db.grades.map(g=>{
                const student = db.students.find(s=>s.id===g.sid);
                return (
                  <tr key={g.id} className="hover:bg-gray-50">
                    <td className="px-4 py-3">
                      <div className="flex items-center gap-2"><Avatar name={student?.name||"?"} sz="sm"/><span className="text-sm font-semibold">{student?.name||"Unknown"}</span></div>
                    </td>
                    <td className="px-4 py-3"><span className="text-xs font-mono font-bold bg-gray-100 px-2 py-0.5 rounded">{g.code}</span></td>
                    <td className="px-4 py-3 text-xs text-gray-500">{g.sem}</td>
                    <td className="px-4 py-3 text-sm text-gray-700">{g.cat}/30</td>
                    <td className="px-4 py-3 text-sm text-gray-700">{g.exam}/70</td>
                    <td className="px-4 py-3 text-sm font-bold text-gray-900">{g.total}/100</td>
                    <td className="px-4 py-3"><span className={`text-sm font-bold ${GC[g.grade]||"text-gray-600"}`}>{g.grade}</span></td>
                    <td className="px-4 py-3 text-sm font-bold text-gray-700">{g.pts.toFixed(1)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
          {db.grades.length===0&&<div className="text-center py-10 text-gray-400 text-sm">No grades recorded</div>}
        </div>
      )}

      {modal==="exam" && (
        <Modal title="Schedule Exam" onClose={()=>setModal(null)}>
          <div className="space-y-4">
            <Sel label="Course" value={form.cid} onChange={e=>setForm({...form,cid:e.target.value})}>
              {db.courses.map(c=><option key={c.id} value={c.id}>{c.code} — {c.name}</option>)}
            </Sel>
            <Sel label="Exam Type" value={form.type} onChange={e=>setForm({...form,type:e.target.value})}>
              {["CAT 1","CAT 2","Midterm","Final Exam","Supplementary"].map(t=><option key={t}>{t}</option>)}
            </Sel>
            <div className="grid grid-cols-2 gap-3">
              <Input label="Date" type="date" value={form.date} onChange={e=>setForm({...form,date:e.target.value})} />
              <Input label="Time" type="time" value={form.time} onChange={e=>setForm({...form,time:e.target.value})} />
              <Input label="Duration (min)" type="number" value={form.dur} onChange={e=>setForm({...form,dur:e.target.value})} />
              <Input label="Max Score" type="number" value={form.max} onChange={e=>setForm({...form,max:e.target.value})} />
            </div>
            <Input label="Venue" value={form.venue} onChange={e=>setForm({...form,venue:e.target.value})} />
          </div>
          <div className="flex justify-end gap-3 mt-6">
            <Btn v="sec" onClick={()=>setModal(null)}>Cancel</Btn>
            <Btn onClick={saveExam} disabled={!form.date||!form.venue}>Schedule</Btn>
          </div>
        </Modal>
      )}

      {modal==="grade" && (
        <Modal title="Record Grade" onClose={()=>setModal(null)}>
          <div className="space-y-4">
            <Sel label="Student" value={gradeForm.sid} onChange={e=>setGradeForm({...gradeForm,sid:e.target.value})}>
              {db.students.filter(s=>s.status==="active").map(s=><option key={s.id} value={s.id}>{s.name}</option>)}
            </Sel>
            <Sel label="Course" value={gradeForm.cid} onChange={e=>setGradeForm({...gradeForm,cid:e.target.value})}>
              {db.courses.map(c=><option key={c.id} value={c.id}>{c.code} — {c.name}</option>)}
            </Sel>
            <Input label="Semester" value={gradeForm.sem} onChange={e=>setGradeForm({...gradeForm,sem:e.target.value})} placeholder="e.g. S1/2024" />
            <div className="grid grid-cols-2 gap-3">
              <Input label="CAT Score (out of 30)" type="number" value={gradeForm.cat} onChange={e=>setGradeForm({...gradeForm,cat:e.target.value})} />
              <Input label="Exam Score (out of 70)" type="number" value={gradeForm.exam} onChange={e=>setGradeForm({...gradeForm,exam:e.target.value})} />
            </div>
            {gradeForm.cat && gradeForm.exam && (
              <div className="bg-gray-50 rounded-xl p-3 text-center">
                <p className="text-xs text-gray-500">Calculated Grade</p>
                <p className={`text-2xl font-bold ${GC[calcGrade(+gradeForm.cat + +gradeForm.exam).grade]}`}>
                  {calcGrade(+gradeForm.cat + +gradeForm.exam).grade}
                </p>
                <p className="text-xs text-gray-500">Total: {+gradeForm.cat + +gradeForm.exam}/100</p>
              </div>
            )}
          </div>
          <div className="flex justify-end gap-3 mt-6">
            <Btn v="sec" onClick={()=>setModal(null)}>Cancel</Btn>
            <Btn onClick={saveGrade} disabled={!gradeForm.cat||!gradeForm.exam}>Save Grade</Btn>
          </div>
        </Modal>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// TRANSCRIPTS & CERTIFICATES MODULE — COMPLETE IMPLEMENTATION
// ════════════════════════════════════════════════════════════════

// Grade entry helper (reuse calcGrade logic inline)
const calcGradeLocal = (total) => {
  if (total >= 70) return { grade:"A",  pts:4.0 };
  if (total >= 60) return { grade:"A-", pts:3.7 };
  if (total >= 55) return { grade:"B+", pts:3.3 };
  if (total >= 50) return { grade:"B",  pts:3.0 };
  if (total >= 45) return { grade:"B-", pts:2.7 };
  if (total >= 40) return { grade:"C+", pts:2.3 };
  if (total >= 35) return { grade:"C",  pts:2.0 };
  if (total >= 30) return { grade:"D",  pts:1.0 };
  return { grade:"F", pts:0.0 };
};

// Unique doc serial counter (session-based, increments per generation)
let _docSerial = 1000 + Math.floor(Math.random()*8000);
const nextSerial = () => { _docSerial++; return _docSerial; };

function Transcripts({ db, setDb, notify }) {
  const [selectedId, setSelectedId] = useState(db.students[0]?.id || "");
  const [docType, setDocType] = useState("transcript");
  const [activeDoc, setActiveDoc]   = useState(null); // {id, docType, studentId, serial, issuedAt, docId}
  const [search, setSearch]   = useState("");
  const [tab, setTab]         = useState("generate");   // "generate" | "history" | "verify" | "grades"
  const [docLog, setDocLog]   = useState([]);           // issued document log
  const [verifyCode, setVerifyCode] = useState("");
  const [verifyResult, setVerifyResult] = useState(null);
  const [showEmailModal, setShowEmailModal] = useState(false);
  const [emailTo, setEmailTo]   = useState("");
  const [emailNote, setEmailNote] = useState("");
  const [emailSent, setEmailSent] = useState(false);
  // Grade entry from Transcripts
  const [showGradeModal, setShowGradeModal] = useState(false);
  const [gradeForm, setGradeForm] = useState({ cid:"", sem:"S1/2024", cat:"", exam:"" });
  const [showBulkModal, setShowBulkModal] = useState(false);
  const [bulkGrades, setBulkGrades] = useState([]);

  const filtered = db.students.filter(s =>
    `${s.name} ${s.sid} ${s.program}`.toLowerCase().includes(search.toLowerCase()));

  const student  = db.students.find(s=>s.id===selectedId);
  const grades   = db.grades.filter(g=>g.sid===selectedId);
  const payments = db.payments.filter(p=>p.sid===selectedId);

  // Group grades by semester
  const gradeBySem = grades.reduce((acc, g) => {
    if (!acc[g.sem]) acc[g.sem] = [];
    acc[g.sem].push(g);
    return acc;
  }, {});

  const totalCredits  = grades.reduce((a,g)=>a+g.cr,0);
  const totalWeighted = grades.reduce((a,g)=>a+(g.pts*g.cr),0);
  const gpa           = grades.length > 0 ? (totalWeighted/totalCredits).toFixed(2) : "N/A";
  const classification =
    +gpa>=3.6?"First Class Honours":
    +gpa>=3.2?"Second Class Honours (Upper)":
    +gpa>=2.7?"Second Class Honours (Lower)":
    +gpa>=2.0?"Pass":"Incomplete";

  const today  = new Date().toLocaleDateString("en-KE",{day:"2-digit",month:"long",year:"numeric"});
  const nowISO = new Date().toISOString();

  // ── GENERATE DOCUMENT ──────────────────────────────────────────
  const generateDoc = () => {
    const serial = nextSerial();
    const docId  = `BMI/${docType.toUpperCase().slice(0,3)}/${new Date().getFullYear()}/${serial}`;
    const entry  = {
      id: `doc_${Date.now()}`,
      docType, studentId: selectedId,
      studentName: student.name, studentSid: student.sid,
      program: student.program,
      serial, docId,
      issuedAt: nowISO, issuedBy: "Admin (Registrar)",
      gpa, classification,
      status: "issued",
    };
    setActiveDoc(entry);
    setDocLog(prev => [entry, ...prev]);
    if (notify) notify(`${docTypeLabel(docType)} generated for ${student.name}`, "success");
  };

  const docTypeLabel = (t) =>
    t==="transcript"?"Official Transcript":
    t==="certificate"?"Graduation Certificate":
    t==="enrollment"?"Enrollment Letter":"Clearance Certificate";

  // ── REVOKE DOCUMENT ──────────────────────────────────────────
  const revokeDoc = (id) => {
    setDocLog(prev => prev.map(d=>d.id===id?{...d,status:"revoked"}:d));
    if (activeDoc?.id===id) setActiveDoc(prev=>({...prev,status:"revoked"}));
    if (notify) notify("Document revoked successfully","success");
  };

  // ── VERIFY DOCUMENT ──────────────────────────────────────────
  const verifyDoc = () => {
    const found = docLog.find(d=>d.docId.toLowerCase()===verifyCode.trim().toLowerCase());
    setVerifyResult(found || "not_found");
  };

  // ── EMAIL DOCUMENT ──────────────────────────────────────────
  const sendEmail = () => {
    setEmailSent(true);
    setTimeout(()=>{setShowEmailModal(false);setEmailSent(false);setEmailTo("");setEmailNote("");},1800);
    if (notify) notify(`Document emailed to ${emailTo}`,"success");
  };

  // ── SAVE GRADE FROM TRANSCRIPTS ──────────────────────────────
  const saveGradeFromTranscripts = () => {
    const course = db.courses.find(c=>c.id===gradeForm.cid);
    if (!course||!gradeForm.cat||!gradeForm.exam) return;
    const total = +gradeForm.cat + +gradeForm.exam;
    const { grade, pts } = calcGradeLocal(total);
    const existing = db.grades.find(g=>g.sid===selectedId&&g.cid===gradeForm.cid&&g.sem===gradeForm.sem);
    if (existing) {
      setDb(prev=>({...prev, grades: prev.grades.map(g=>
        g.id===existing.id?{...g,cat:+gradeForm.cat,exam:+gradeForm.exam,total,grade,pts}:g)}));
    } else {
      const newG = {
        id:`g${Date.now()}`, sid:selectedId, cid:gradeForm.cid,
        code:course.code, name:course.name, sem:gradeForm.sem,
        cat:+gradeForm.cat, exam:+gradeForm.exam, total, grade, pts, cr:course.credits
      };
      setDb(prev=>({...prev, grades:[...prev.grades, newG]}));
    }
    setShowGradeModal(false);
    setGradeForm({cid:"",sem:"S1/2024",cat:"",exam:""});
    if (notify) notify("Grade saved successfully","success");
  };

  // ── BULK GRADE INIT ──────────────────────────────────────────
  const initBulkGrade = () => {
    const enrolled = db.courses.filter(c=>c.enrolled.includes(selectedId));
    setBulkGrades(enrolled.map(c=>{
      const ex = db.grades.find(g=>g.sid===selectedId&&g.cid===c.id);
      return { cid:c.id, code:c.code, name:c.name, cr:c.credits, sem:"S1/2024",
               cat: ex?ex.cat:"", exam: ex?ex.exam:"" };
    }));
    setShowBulkModal(true);
  };

  const saveBulkGrades = () => {
    bulkGrades.forEach(bg=>{
      if (!bg.cat||!bg.exam) return;
      const total = +bg.cat + +bg.exam;
      const {grade,pts} = calcGradeLocal(total);
      const existing = db.grades.find(g=>g.sid===selectedId&&g.cid===bg.cid&&g.sem===bg.sem);
      if (existing) {
        setDb(prev=>({...prev,grades:prev.grades.map(g=>
          g.id===existing.id?{...g,cat:+bg.cat,exam:+bg.exam,total,grade,pts}:g)}));
      } else {
        setDb(prev=>({...prev,grades:[...prev.grades,{
          id:`g${Date.now()}_${bg.cid}`,sid:selectedId,cid:bg.cid,
          code:bg.code,name:bg.name,sem:bg.sem,
          cat:+bg.cat,exam:+bg.exam,total,grade,pts,cr:bg.cr
        }]}));
      }
    });
    setShowBulkModal(false);
    if (notify) notify("Bulk grades saved","success");
  };

  // ── PRINT STYLES (injected dynamically) ──────────────────────
  const doPrint = () => {
    const printArea = document.getElementById("bmi-doc-preview");
    if (!printArea) return;
    const win = window.open("","_blank","width=900,height=700");
    win.document.write(`
      <html><head><title>${activeDoc?.docId||"BMI Document"}</title>
      <style>
        body{font-family:Georgia,serif;padding:32px;color:#111;background:#fff;max-width:820px;margin:0 auto}
        h1,h2{margin:0} table{border-collapse:collapse;width:100%} td,th{padding:6px 10px;border:1px solid #ddd;font-size:12px}
        th{background:#0f2044;color:#fff} .gold{color:#c9a84c} .no-print{display:none}
        @media print{body{padding:0}}
      </style></head><body>
      ${printArea.innerHTML}
      </body></html>`);
    win.document.close();
    setTimeout(()=>{win.print();},400);
  };

  // (computed values already declared above)


  // ── DOCUMENT PREVIEW COMPONENT ──────────────────────────────
  const DocPreview = ({ doc, st, gs, pmts, brs }) => {
    if (!doc || !st) return null;
    const docGrades = gs;
    const bySem = docGrades.reduce((acc,g)=>{if(!acc[g.sem])acc[g.sem]=[];acc[g.sem].push(g);return acc;},{});
    const tc  = docGrades.reduce((a,g)=>a+g.cr,0);
    const tw  = docGrades.reduce((a,g)=>a+(g.pts*g.cr),0);
    const cgpa = tc>0?(tw/tc).toFixed(2):"N/A";
    const cls  = +cgpa>=3.6?"First Class Honours":+cgpa>=3.2?"Second Class Honours (Upper)":+cgpa>=2.7?"Second Class Honours (Lower)":+cgpa>=2.0?"Pass":"Incomplete";
    const isRevoked = doc.status==="revoked";
    const feeCleared = pmts.every(p=>p.status==="paid")||pmts.length===0;
    const libCleared = brs.filter(b=>b.sid===st.id&&b.status!=="returned").length===0;
    const issueDate  = new Date(doc.issuedAt).toLocaleDateString("en-KE",{day:"2-digit",month:"long",year:"numeric"});

    return (
      <div id="bmi-doc-preview" style={{fontFamily:"Georgia,serif",position:"relative"}}>
        {isRevoked&&(
          <div style={{position:"absolute",inset:0,display:"flex",alignItems:"center",justifyContent:"center",zIndex:10,pointerEvents:"none"}}>
            <div style={{fontSize:64,fontWeight:900,color:"rgba(239,68,68,0.15)",transform:"rotate(-30deg)",letterSpacing:4,border:"6px solid rgba(239,68,68,0.12)",padding:"6px 20px",borderRadius:8}}>REVOKED</div>
          </div>
        )}
        {/* Letterhead */}
        <div style={{background:"linear-gradient(135deg,#0f2044,#1a3a6e)",padding:"18px 22px",borderBottom:"4px solid #c9a84c",textAlign:"center"}}>
          <div style={{display:"flex",alignItems:"center",justifyContent:"center",gap:10,color:"white",marginBottom:5}}>
            <div style={{width:38,height:38,background:"#c9a84c",borderRadius:8,display:"flex",alignItems:"center",justifyContent:"center",flexShrink:0}}>
              <GraduationCap size={20} color="white"/>
            </div>
            <div style={{textAlign:"left"}}>
              <div style={{fontWeight:700,fontSize:16,letterSpacing:3,color:"white"}}>BMI UNIVERSITY</div>
              <div style={{fontSize:9,color:"rgba(255,255,255,0.6)",letterSpacing:2}}>NAIROBI, KENYA · ESTABLISHED 2005</div>
            </div>
          </div>
          <div style={{color:"#c9a84c",fontSize:9,letterSpacing:1.5}}>COMMISSION FOR UNIVERSITY EDUCATION ACCREDITED · ISO 9001:2015 CERTIFIED</div>
          <div style={{color:"rgba(255,255,255,0.4)",fontSize:9,marginTop:2}}>P.O. Box 12345-00100, Nairobi · +254 20 123 4567 · registrar@bmi.ac.ke · www.bmi.ac.ke</div>
        </div>
        <div style={{padding:"16px 20px"}}>
          {/* Title */}
          <div style={{textAlign:"center",marginBottom:14}}>
            <div style={{display:"inline-block",borderBottom:"2px solid #c9a84c",paddingBottom:5}}>
              <div style={{fontWeight:700,fontSize:13,color:"#0f2044",letterSpacing:3,textTransform:"uppercase"}}>
                {doc.docType==="transcript"?"OFFICIAL ACADEMIC TRANSCRIPT":
                 doc.docType==="certificate"?"CERTIFICATE OF GRADUATION":
                 doc.docType==="enrollment"?"ENROLLMENT CONFIRMATION LETTER":"CLEARANCE CERTIFICATE"}
              </div>
            </div>
            <div style={{fontSize:10,color:"#9ca3af",marginTop:5}}>
              Doc ID: <strong>{doc.docId}</strong> &nbsp;·&nbsp; Issued: <strong>{issueDate}</strong> &nbsp;·&nbsp; By: {doc.issuedBy}
            </div>
          </div>
          {/* Student box */}
          <div style={{border:"1px solid #e5e7eb",borderRadius:8,padding:"10px 14px",marginBottom:14,background:"#f9fafb",display:"grid",gridTemplateColumns:"1fr 1fr",gap:"3px 28px"}}>
            {[["Full Name",st.name],["Student ID",st.sid],["Programme",st.program],["Department",st.dept],
              ["Academic Year",`Year ${st.year}, Semester ${st.sem}`],["Nationality",st.nationality||"Kenyan"],
              ["Date of Birth",st.dob||"—"],["Status",st.status.charAt(0).toUpperCase()+st.status.slice(1)]
            ].map(([l,v])=>(
              <div key={l} style={{display:"flex",gap:6,alignItems:"baseline"}}>
                <span style={{color:"#6b7280",fontSize:10,width:100,flexShrink:0}}>{l}:</span>
                <span style={{fontWeight:700,color:"#111827",fontSize:10}}>{v}</span>
              </div>
            ))}
          </div>

          {/* TRANSCRIPT */}
          {doc.docType==="transcript" && (
            <div>
              <p style={{fontSize:10,color:"#6b7280",fontStyle:"italic",marginBottom:8}}>Official academic record maintained by the Registrar's Office, BMI University.</p>
              {Object.keys(bySem).length===0?(
                <div style={{textAlign:"center",padding:"20px",border:"1px dashed #d1d5db",borderRadius:8,color:"#9ca3af",fontSize:12}}>No academic records on file</div>
              ):Object.entries(bySem).map(([sem,semGs])=>{
                const sc=semGs.reduce((a,g)=>a+g.cr,0);
                const sgpa=sc>0?(semGs.reduce((a,g)=>a+(g.pts*g.cr),0)/sc).toFixed(2):"—";
                return (
                  <div key={sem} style={{marginBottom:12}}>
                    <div style={{background:"#0f2044",color:"white",padding:"5px 10px",borderRadius:"6px 6px 0 0",display:"flex",justifyContent:"space-between"}}>
                      <span style={{fontSize:10,fontWeight:700,letterSpacing:1}}>SEMESTER: {sem}</span>
                      <span style={{fontSize:10,color:"rgba(255,255,255,0.6)"}}>Sem GPA: {sgpa}</span>
                    </div>
                    <table style={{width:"100%",borderCollapse:"collapse",border:"1px solid #e5e7eb",borderTop:"none",fontSize:10}}>
                      <thead style={{background:"#f9fafb"}}>
                        <tr>{["Code","Course","Cr","CAT/30","Exam/70","Total","Grade","Pts"].map(h=>(
                          <th key={h} style={{textAlign:"left",padding:"5px 8px",color:"#6b7280",fontWeight:600,borderBottom:"1px solid #e5e7eb"}}>{h}</th>
                        ))}</tr>
                      </thead>
                      <tbody>
                        {semGs.map((g,i)=>(
                          <tr key={g.id} style={{background:i%2===0?"#fff":"#f9fafb"}}>
                            <td style={{padding:"4px 8px",fontFamily:"monospace",fontWeight:700,color:"#0f2044"}}>{g.code}</td>
                            <td style={{padding:"4px 8px",color:"#374151"}}>{g.name}</td>
                            <td style={{padding:"4px 8px",textAlign:"center"}}>{g.cr}</td>
                            <td style={{padding:"4px 8px",textAlign:"center"}}>{g.cat}</td>
                            <td style={{padding:"4px 8px",textAlign:"center"}}>{g.exam}</td>
                            <td style={{padding:"4px 8px",textAlign:"center",fontWeight:700}}>{g.total}</td>
                            <td style={{padding:"4px 8px",textAlign:"center",fontWeight:700,fontSize:13,
                              color:g.grade==="A"||g.grade==="A-"?"#059669":g.grade==="B+"||g.grade==="B"?"#2563eb":g.grade==="F"?"#dc2626":"#d97706"}}>{g.grade}</td>
                            <td style={{padding:"4px 8px",textAlign:"center",color:"#6b7280"}}>{g.pts.toFixed(1)}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                );
              })}
              <div style={{display:"grid",gridTemplateColumns:"1fr 1fr 1fr 1fr",gap:6,marginTop:10}}>
                {[["Total Credits",tc],["CGPA",cgpa],["Courses",docGrades.length],["Admitted",st.admitted||"—"]].map(([l,v])=>(
                  <div key={l} style={{background:"rgba(15,32,68,0.05)",borderRadius:7,padding:"7px 8px",textAlign:"center"}}>
                    <div style={{fontSize:9,color:"#6b7280"}}>{l}</div>
                    <div style={{fontWeight:700,color:"#0f2044",fontSize:12,marginTop:1}}>{v}</div>
                  </div>
                ))}
              </div>
              <div style={{marginTop:7,background:"rgba(201,168,76,0.1)",border:"1px solid rgba(201,168,76,0.3)",borderRadius:7,padding:"7px 14px",textAlign:"center"}}>
                <div style={{fontSize:9,color:"#6b7280"}}>Degree Classification</div>
                <div style={{fontWeight:700,color:"#c9a84c",fontSize:13}}>{cls}</div>
              </div>
              <div style={{display:"grid",gridTemplateColumns:"1fr 1fr 1fr",gap:20,marginTop:8}}>
                {["Registrar","Dean of Faculty","Vice-Chancellor"].map(t=>(
                  <div key={t} style={{textAlign:"center",borderTop:"2px solid #9ca3af",paddingTop:6,marginTop:28}}>
                    <div style={{fontSize:10,fontWeight:600,color:"#374151"}}>{t}</div>
                    <div style={{fontSize:9,color:"#9ca3af"}}>BMI University</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* CERTIFICATE */}
          {doc.docType==="certificate" && (
            <div style={{textAlign:"center",padding:"8px 0"}}>
              <div style={{border:"2px solid rgba(201,168,76,0.4)",borderRadius:14,padding:20,position:"relative",overflow:"hidden"}}>
                <div style={{position:"absolute",inset:0,opacity:0.04,backgroundImage:"radial-gradient(circle,#c9a84c 1px,transparent 1px)",backgroundSize:"18px 18px"}}/>
                <div style={{position:"relative"}}>
                  <div style={{fontSize:24,marginBottom:10}}>🎓</div>
                  <div style={{fontSize:11,color:"#6b7280",fontStyle:"italic"}}>This is to certify that</div>
                  <div style={{fontSize:22,fontWeight:700,color:"#0f2044",margin:"10px 0"}}>{st.name}</div>
                  <div style={{fontSize:11,color:"#6b7280",marginBottom:6}}>having satisfied all requirements, is admitted to the degree of</div>
                  <div style={{fontSize:16,fontWeight:700,color:"#c9a84c",margin:"10px 0"}}>Bachelor of {st.program}</div>
                  <div style={{fontSize:11,color:"#6b7280"}}>with CGPA</div>
                  <div style={{fontSize:24,fontWeight:700,color:"#0f2044",margin:"6px 0"}}>{cgpa} / 4.0</div>
                  <div style={{fontWeight:700,color:"#c9a84c",fontSize:12}}>{cls}</div>
                  {st.graduated&&<div style={{fontSize:10,color:"#6b7280",marginTop:6}}>Conferred: <strong>{st.graduated}</strong></div>}
                  <div style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:36,marginTop:28}}>
                    {[["Prof. J. Mwangi, PhD","Vice-Chancellor"],["Dr. A. Odhiambo","Registrar"]].map(([n,r])=>(
                      <div key={r} style={{borderTop:"2px solid #9ca3af",paddingTop:5,marginTop:28}}>
                        <div style={{fontSize:10,fontWeight:600,color:"#374151"}}>{n}</div>
                        <div style={{fontSize:9,color:"#9ca3af"}}>{r}</div>
                      </div>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* ENROLLMENT */}
          {doc.docType==="enrollment" && (
            <div style={{fontSize:11,color:"#374151",lineHeight:1.8}}>
              <div style={{textAlign:"right",fontSize:10,color:"#9ca3af",marginBottom:12}}>{issueDate}</div>
              <p>To Whom It May Concern,</p>
              <p><strong>RE: CONFIRMATION OF ENROLLMENT — {st.name.toUpperCase()} ({st.sid})</strong></p>
              <p>This letter confirms that <strong>{st.name}</strong> (ID: <strong>{st.sid}</strong>) is currently enrolled as a full-time student at BMI University, Nairobi, pursuing a <strong>Bachelor of {st.program}</strong> in the Department of <strong>{st.dept}</strong>, Year {st.year} Semester {st.sem}.</p>
              <p>The student is in good academic standing with a Cumulative GPA of <strong>{cgpa}</strong> and has completed <strong>{tc}</strong> credit hours to date.</p>
              {pmts.filter(p=>p.status==="paid").length>0&&(
                <p>The most recent tuition payment of <strong>KES {pmts.filter(p=>p.status==="paid").slice(-1)[0]?.amount?.toLocaleString()}</strong> was recorded on <strong>{pmts.filter(p=>p.status==="paid").slice(-1)[0]?.paid}</strong>.</p>
              )}
              <p>This letter is issued for official purposes at the student's request and is valid for 90 days. For verification quote document ID <strong>{doc.docId}</strong>.</p>
              <div style={{marginTop:20}}>
                <p>Yours faithfully,</p>
                <div style={{borderTop:"2px solid #9ca3af",paddingTop:5,marginTop:28,width:140}}>
                  <div style={{fontSize:10,fontWeight:600,color:"#374151"}}>Dr. A. Odhiambo</div>
                  <div style={{fontSize:9,color:"#9ca3af"}}>Registrar, BMI University · {issueDate}</div>
                </div>
              </div>
            </div>
          )}

          {/* CLEARANCE */}
          {doc.docType==="clearance" && (
            <div style={{fontSize:11,color:"#374151",lineHeight:1.8}}>
              <p><strong>RE: CLEARANCE CERTIFICATE — {st.name.toUpperCase()} ({st.sid})</strong></p>
              <p>This certifies that the above-named student has been cleared by the following departments:</p>
              <div style={{marginTop:8,marginBottom:8}}>
                {[
                  ["Finance Office",feeCleared,feeCleared?"All fees settled":"Outstanding balance — NOT CLEARED"],
                  ["Library",libCleared,libCleared?"No outstanding loans":"Books unreturned — NOT CLEARED"],
                  ["Academic Registrar",docGrades.length>0,"All grade records complete"],
                  ["Student Affairs",st.status==="active"||st.status==="graduated","No disciplinary matters on record"],
                  ["Examination Office",true,"All examinations fulfilled"],
                ].map(([dept,cleared,note])=>(
                  <div key={dept} style={{display:"flex",alignItems:"center",justifyContent:"space-between",padding:"7px 10px",marginBottom:5,borderRadius:7,
                    background:cleared?"#f0fdf4":"#fef2f2",border:`1px solid ${cleared?"#bbf7d0":"#fecaca"}`}}>
                    <div>
                      <div style={{fontWeight:700,fontSize:10,color:"#111827"}}>{dept}</div>
                      <div style={{fontSize:9,color:cleared?"#16a34a":"#dc2626"}}>{note}</div>
                    </div>
                    <span style={{fontSize:16}}>{cleared?"✅":"❌"}</span>
                  </div>
                ))}
              </div>
              <p style={{fontSize:9,color:"#6b7280",fontStyle:"italic"}}>Valid 30 days from issue for official/academic purposes only.</p>
              <div style={{display:"grid",gridTemplateColumns:"1fr 1fr",gap:36,marginTop:16}}>
                {["Dean of Students","Registrar"].map(t=>(
                  <div key={t} style={{borderTop:"2px solid #9ca3af",paddingTop:5,marginTop:28}}>
                    <div style={{fontSize:10,fontWeight:600,color:"#374151"}}>{t}</div>
                    <div style={{fontSize:9,color:"#9ca3af"}}>BMI University</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Footer */}
          <div style={{marginTop:18,paddingTop:10,borderTop:"1px solid #e5e7eb",textAlign:"center",fontSize:9,color:"#9ca3af"}}>
            <div style={{fontWeight:600,color:"#6b7280",marginBottom:1}}>IMPORTANT: Valid only with official university seal and authorised signature.</div>
            <div>ID: {doc.docId} · Serial: {doc.serial} · {new Date(doc.issuedAt).toLocaleString("en-KE")} · {doc.issuedBy}</div>
            <div>Verify at: www.bmi.ac.ke/verify or +254 20 123 4567</div>
          </div>
        </div>
      </div>
    );
  };

  // ── MAIN RETURN ───────────────────────────────────────────────
  return (
    <div>
      <PageHeader
        title="Transcripts & Certificates"
        sub="Issue, manage, verify and print official academic documents"
        action={
          <div className="flex gap-2">
            <Btn v="sec" sz="sm" ic={ShieldCheck} onClick={()=>setTab("verify")}>Verify Doc</Btn>
            <Btn v="sec" sz="sm" ic={BarChart3} onClick={()=>setTab("history")}>Issued Log</Btn>
          </div>
        }
      />

      {/* Module Tabs */}
      <div className="flex gap-1 mb-5 bg-gray-100 p-1 rounded-xl w-fit overflow-x-auto">
        {[["generate","Generate"],["grades","Enter Grades"],["history",`Log (${docLog.length})`],["verify","Verify"]].map(([t,l])=>(
          <button key={t} onClick={()=>setTab(t)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all whitespace-nowrap ${tab===t?"bg-white shadow text-[#0f2044]":"text-gray-500 hover:text-gray-700"}`}>{l}</button>
        ))}
      </div>

      {/* ══ TAB: GENERATE ══ */}
      {tab==="generate" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">

          {/* Left controls */}
          <div className="space-y-4">
            {/* Student selector */}
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4">
              <h3 className="font-bold text-gray-900 text-sm mb-3 flex items-center gap-2"><Users size={13} className="text-[#0f2044]"/>Select Student</h3>
              <div className="relative mb-2">
                <Search size={12} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"/>
                <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Name, ID or program..."
                  className="w-full pl-8 pr-3 py-2 border border-gray-200 rounded-xl text-xs focus:outline-none focus:ring-2 focus:ring-[#0f2044]/20"/>
              </div>
              <div className="space-y-1 max-h-48 overflow-y-auto">
                {filtered.map(s=>{
                  const sg=db.grades.filter(g=>g.sid===s.id);
                  const sgpa=sg.length>0?(sg.reduce((a,g)=>a+(g.pts*g.cr),0)/sg.reduce((a,g)=>a+g.cr,0)).toFixed(2):"—";
                  return (
                    <button key={s.id} onClick={()=>{setSelectedId(s.id);setActiveDoc(null);}}
                      className={`w-full flex items-center gap-2 p-2 rounded-xl text-left transition-all ${selectedId===s.id?"bg-[#0f2044]/5 border border-[#0f2044]/20":"hover:bg-gray-50"}`}>
                      <Avatar name={s.name} sz="sm"/>
                      <div className="flex-1 min-w-0">
                        <p className="text-xs font-semibold truncate">{s.name}</p>
                        <p className="text-xs text-gray-400 font-mono">{s.sid}</p>
                      </div>
                      <div className="flex flex-col items-end gap-0.5">
                        <span className={`text-xs font-bold ${+sgpa>=3.5?"text-emerald-600":+sgpa>=3.0?"text-blue-600":"text-amber-600"}`}>{sgpa}</span>
                        <Badge s={s.status}/>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>

            {/* Student quick stats */}
            {student && (
              <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4">
                <div className="flex items-center gap-2.5 mb-3">
                  <Avatar name={student.name} sz="md"/>
                  <div className="min-w-0">
                    <p className="font-bold text-sm truncate">{student.name}</p>
                    <p className="text-xs font-mono text-gray-400">{student.sid}</p>
                  </div>
                </div>
                <div className="grid grid-cols-3 gap-1.5 text-xs">
                  {[["GPA",gpa],["Credits",totalCredits],["Courses",grades.length]].map(([l,v])=>(
                    <div key={l} className="bg-gray-50 rounded-lg p-2 text-center">
                      <p className="text-gray-400">{l}</p>
                      <p className="font-bold text-gray-800">{v}</p>
                    </div>
                  ))}
                </div>
                {payments.some(p=>p.status!=="paid")&&(
                  <div className="mt-2 bg-red-50 border border-red-100 rounded-xl px-3 py-1.5 flex items-center gap-1.5">
                    <AlertTriangle size={11} className="text-red-500 flex-shrink-0"/>
                    <p className="text-xs text-red-600 font-semibold">Fee balance outstanding</p>
                  </div>
                )}
                {db.borrows.some(b=>b.sid===selectedId&&b.status!=="returned")&&(
                  <div className="mt-1.5 bg-amber-50 border border-amber-100 rounded-xl px-3 py-1.5 flex items-center gap-1.5">
                    <AlertTriangle size={11} className="text-amber-500 flex-shrink-0"/>
                    <p className="text-xs text-amber-600 font-semibold">Library books not returned</p>
                  </div>
                )}
              </div>
            )}

            {/* Document type */}
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4">
              <h3 className="font-bold text-gray-900 text-sm mb-3 flex items-center gap-2"><FileText size={13} className="text-[#0f2044]"/>Document Type</h3>
              <div className="space-y-1.5">
                {[
                  ["transcript","Official Transcript","Full grades, GPA, classification",FileText],
                  ["certificate","Graduation Certificate","For graduating students",Award],
                  ["enrollment","Enrollment Letter","Proof of active enrollment",UserCheck],
                  ["clearance","Clearance Certificate","Departmental clearance check",ShieldCheck],
                ].map(([t,l,sub,Icon])=>(
                  <button key={t} onClick={()=>{setDocType(t);setActiveDoc(null);}}
                    className={`w-full text-left px-3 py-2.5 rounded-xl border transition-all flex items-start gap-2.5
                      ${docType===t?"border-[#0f2044] bg-[#0f2044]/5":"border-gray-200 hover:border-gray-300"}`}>
                    <Icon size={14} className={`mt-0.5 flex-shrink-0 ${docType===t?"text-[#0f2044]":"text-gray-400"}`}/>
                    <div>
                      <p className={`text-xs font-semibold ${docType===t?"text-[#0f2044]":"text-gray-700"}`}>{l}</p>
                      <p className="text-xs text-gray-400">{sub}</p>
                    </div>
                  </button>
                ))}
              </div>

              <div className="mt-3 space-y-2">
                <button onClick={generateDoc} disabled={!student}
                  className="w-full flex items-center justify-center gap-2 bg-[#0f2044] text-white rounded-xl px-4 py-2.5 text-sm font-semibold hover:bg-[#1a3260] disabled:opacity-40 transition-colors">
                  <FileBadge size={14}/>{activeDoc?"Regenerate":"Generate Document"}
                </button>
                {activeDoc&&(
                  <>
                    <div className="grid grid-cols-2 gap-2">
                      <button onClick={doPrint}
                        className="flex items-center justify-center gap-1.5 border border-gray-200 text-gray-700 rounded-xl py-2 text-xs font-semibold hover:bg-gray-50">
                        <Printer size={12}/>Print / PDF
                      </button>
                      <button onClick={()=>{setEmailTo(student?.email||"");setShowEmailModal(true);}}
                        className="flex items-center justify-center gap-1.5 border border-blue-200 text-blue-700 rounded-xl py-2 text-xs font-semibold hover:bg-blue-50">
                        <Mail size={12}/>Email
                      </button>
                    </div>
                    {activeDoc.status!=="revoked"&&(
                      <button onClick={()=>revokeDoc(activeDoc.id)}
                        className="w-full flex items-center justify-center gap-1.5 border border-red-200 text-red-600 rounded-xl py-2 text-xs font-semibold hover:bg-red-50">
                        <XCircle size={12}/>Revoke Document
                      </button>
                    )}
                  </>
                )}
              </div>
            </div>
          </div>

          {/* Document preview */}
          <div className="lg:col-span-2">
            {!activeDoc?(
              <div className="bg-gray-50 rounded-2xl border-2 border-dashed border-gray-200 flex items-center justify-center min-h-80 text-center p-8">
                <div>
                  <FileBadge size={44} className="text-gray-200 mx-auto mb-4"/>
                  <p className="text-gray-600 font-bold">No document generated yet</p>
                  <p className="text-gray-400 text-sm mt-1">Select a student, pick a document type, then click Generate</p>
                  {student&&(
                    <div className="mt-4 bg-white rounded-xl border border-gray-200 px-4 py-3 inline-block text-left">
                      <p className="text-xs text-gray-400">Ready to generate for:</p>
                      <p className="text-sm font-bold text-[#0f2044]">{student.name}</p>
                      <p className="text-xs font-mono text-gray-400">{student.sid}</p>
                    </div>
                  )}
                </div>
              </div>
            ):(
              <div className="bg-white rounded-2xl border border-gray-200 shadow-lg overflow-hidden">
                {/* Action bar */}
                <div className="flex items-center justify-between px-4 py-2.5 bg-gray-50 border-b border-gray-100">
                  <div className="flex items-center gap-2">
                    <div className={`w-2 h-2 rounded-full ${activeDoc.status==="revoked"?"bg-red-500 animate-pulse":"bg-emerald-500"}`}/>
                    <span className="text-xs font-mono font-semibold text-gray-600">{activeDoc.docId}</span>
                    {activeDoc.status==="revoked"&&<span className="text-xs text-red-500 font-bold">· REVOKED</span>}
                  </div>
                  <div className="flex gap-1">
                    <button onClick={doPrint} className="flex items-center gap-1 text-xs font-semibold text-gray-600 hover:text-[#0f2044] px-2 py-1 rounded-lg hover:bg-gray-100">
                      <Printer size={11}/>Print
                    </button>
                    <button onClick={()=>{setEmailTo(student?.email||"");setShowEmailModal(true);}} className="flex items-center gap-1 text-xs font-semibold text-blue-600 px-2 py-1 rounded-lg hover:bg-blue-50">
                      <Mail size={11}/>Email
                    </button>
                    {activeDoc.status!=="revoked"&&(
                      <button onClick={()=>revokeDoc(activeDoc.id)} className="flex items-center gap-1 text-xs font-semibold text-red-500 px-2 py-1 rounded-lg hover:bg-red-50">
                        <XCircle size={11}/>Revoke
                      </button>
                    )}
                  </div>
                </div>
                <div className="overflow-y-auto max-h-[68vh] p-1">
                  <DocPreview doc={activeDoc} st={student} gs={grades} pmts={payments} brs={db.borrows}/>
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ══ TAB: GRADE ENTRY ══ */}
      {tab==="grades" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
          <div className="space-y-4">
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-4">
              <h3 className="font-bold text-sm mb-3">Select Student</h3>
              <div className="relative mb-2">
                <Search size={12} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400"/>
                <input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search..."
                  className="w-full pl-8 pr-3 py-2 border border-gray-200 rounded-xl text-xs focus:outline-none"/>
              </div>
              <div className="space-y-1 max-h-56 overflow-y-auto">
                {filtered.map(s=>(
                  <button key={s.id} onClick={()=>setSelectedId(s.id)}
                    className={`w-full flex items-center gap-2 p-2 rounded-xl text-left ${selectedId===s.id?"bg-[#0f2044]/5 border border-[#0f2044]/20":"hover:bg-gray-50"}`}>
                    <Avatar name={s.name} sz="sm"/>
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-semibold truncate">{s.name}</p>
                      <p className="text-xs text-gray-400 font-mono">{s.sid}</p>
                    </div>
                  </button>
                ))}
              </div>
              <div className="mt-3 space-y-2">
                <Btn v="pri" sz="sm" ic={Plus} onClick={()=>{setGradeForm({cid:"",sem:"S1/2024",cat:"",exam:""});setShowGradeModal(true);}} className="w-full justify-center">Add Grade</Btn>
                <Btn v="sec" sz="sm" ic={Layers} onClick={initBulkGrade} className="w-full justify-center">Bulk Entry</Btn>
              </div>
            </div>
          </div>

          <div className="lg:col-span-2">
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
              <div className="flex items-center justify-between p-4 border-b border-gray-50">
                <div>
                  <h3 className="font-bold text-sm">{student?.name||"—"} — Grade Record</h3>
                  <p className="text-xs text-gray-400 mt-0.5">CGPA: {gpa} · {totalCredits} credits · {grades.length} courses</p>
                </div>
                <div className="flex gap-2">
                  <Btn v="sec" sz="sm" ic={Plus} onClick={()=>{setGradeForm({cid:"",sem:"S1/2024",cat:"",exam:""});setShowGradeModal(true);}}>Add Grade</Btn>
                  <Btn v="gold" sz="sm" ic={Layers} onClick={initBulkGrade}>Bulk Entry</Btn>
                </div>
              </div>
              {grades.length===0?(
                <div className="text-center py-14 text-gray-400">
                  <BarChart3 size={32} className="mx-auto mb-3 opacity-30"/>
                  <p className="font-semibold">No grades recorded yet</p>
                  <p className="text-sm mt-1">Use Add Grade or Bulk Entry above</p>
                </div>
              ):(
                <>
                  <table className="w-full">
                    <THead cols={["Course","Semester","CAT/30","Exam/70","Total","Grade","Pts","Cr"]}/>
                    <tbody className="divide-y divide-gray-50">
                      {grades.map(g=>(
                        <tr key={g.id} className="hover:bg-gray-50">
                          <td className="px-4 py-2.5">
                            <p className="text-xs font-mono font-bold text-[#0f2044]">{g.code}</p>
                            <p className="text-xs text-gray-400 truncate max-w-32">{g.name}</p>
                          </td>
                          <td className="px-4 py-2.5 text-xs text-gray-500">{g.sem}</td>
                          <td className="px-4 py-2.5 text-sm font-bold">{g.cat}</td>
                          <td className="px-4 py-2.5 text-sm font-bold">{g.exam}</td>
                          <td className="px-4 py-2.5">
                            <div className="flex items-center gap-1.5">
                              <span className="text-sm font-bold">{g.total}</span>
                              <div className="w-10 h-1.5 bg-gray-100 rounded-full overflow-hidden">
                                <div style={{width:`${g.total}%`,height:"100%",background:g.total>=70?"#10b981":g.total>=55?"#3b82f6":"#f59e0b",borderRadius:4}}/>
                              </div>
                            </div>
                          </td>
                          <td className="px-4 py-2.5"><span className={`text-lg font-bold ${GC[g.grade]||"text-gray-600"}`}>{g.grade}</span></td>
                          <td className="px-4 py-2.5 text-sm text-gray-500">{g.pts.toFixed(1)}</td>
                          <td className="px-4 py-2.5 text-sm text-gray-400">{g.cr}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                  <div className="p-3 border-t border-gray-50 grid grid-cols-3 gap-2">
                    {[["CGPA",gpa,"text-[#0f2044]"],["Total Credits",totalCredits,"text-gray-700"],["Classification",classification.split(" ").slice(0,3).join(" "),"text-[#c9a84c]"]].map(([l,v,c])=>(
                      <div key={l} className="bg-gray-50 rounded-xl p-2.5 text-center">
                        <p className="text-xs text-gray-400">{l}</p>
                        <p className={`text-xs font-bold mt-0.5 ${c}`}>{v}</p>
                      </div>
                    ))}
                  </div>
                </>
              )}
            </div>
          </div>
        </div>
      )}

      {/* ══ TAB: ISSUED LOG ══ */}
      {tab==="history" && (
        <div>
          {docLog.length===0?(
            <div className="text-center py-20 bg-white rounded-2xl border border-gray-100 shadow-sm text-gray-400">
              <FileText size={44} className="mx-auto mb-4 opacity-20"/>
              <p className="font-bold text-lg">No documents issued yet</p>
              <p className="text-sm mt-1">Generated documents appear here with full audit trail</p>
            </div>
          ):(
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
              <div className="p-4 border-b border-gray-50 flex items-center justify-between">
                <h3 className="font-bold text-gray-900">{docLog.length} document{docLog.length!==1?"s":""} issued</h3>
                <span className="text-xs text-gray-400">Click any row to view</span>
              </div>
              <div className="overflow-x-auto">
                <table className="w-full min-w-[700px]">
                  <THead cols={["Document ID","Student","Type","Issued At","Status","Actions"]}/>
                  <tbody className="divide-y divide-gray-50">
                    {docLog.map(d=>(
                      <tr key={d.id} className="hover:bg-gray-50 cursor-pointer" onClick={()=>{setSelectedId(d.studentId);setDocType(d.docType);setActiveDoc(d);setTab("generate");}}>
                        <td className="px-4 py-3 font-mono text-xs font-bold text-[#0f2044]">{d.docId}</td>
                        <td className="px-4 py-3">
                          <div className="flex items-center gap-2">
                            <Avatar name={d.studentName} sz="sm"/>
                            <div>
                              <p className="text-xs font-semibold">{d.studentName}</p>
                              <p className="text-xs text-gray-400 font-mono">{d.studentSid}</p>
                            </div>
                          </div>
                        </td>
                        <td className="px-4 py-3">
                          <Badge s={d.docType==="transcript"?"active":d.docType==="certificate"?"graduated":d.docType==="enrollment"?"reviewing":"completed"}
                            label={docTypeLabel(d.docType)}/>
                        </td>
                        <td className="px-4 py-3 text-xs text-gray-500">{new Date(d.issuedAt).toLocaleString("en-KE",{dateStyle:"medium",timeStyle:"short"})}</td>
                        <td className="px-4 py-3">{d.status==="revoked"?<Badge s="rejected" label="Revoked"/>:<Badge s="active" label="Valid"/>}</td>
                        <td className="px-4 py-3" onClick={e=>e.stopPropagation()}>
                          <div className="flex gap-1">
                            <button onClick={()=>{setSelectedId(d.studentId);setDocType(d.docType);setActiveDoc(d);setTab("generate");}}
                              className="p-1.5 hover:bg-blue-50 rounded-lg text-blue-500 transition-colors"><Eye size={13}/></button>
                            {d.status!=="revoked"&&(
                              <button onClick={()=>revokeDoc(d.id)}
                                className="p-1.5 hover:bg-red-50 rounded-lg text-red-400 transition-colors"><XCircle size={13}/></button>
                            )}
                          </div>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      )}

      {/* ══ TAB: VERIFY ══ */}
      {tab==="verify" && (
        <div className="max-w-lg mx-auto mt-4">
          <div className="bg-white rounded-2xl border border-gray-100 shadow-sm p-6">
            <div className="text-center mb-5">
              <div className="w-14 h-14 bg-[#0f2044]/10 rounded-2xl flex items-center justify-center mx-auto mb-3">
                <ShieldCheck size={26} className="text-[#0f2044]"/>
              </div>
              <h3 className="font-bold text-gray-900 text-lg">Document Verification</h3>
              <p className="text-sm text-gray-500 mt-1">Enter a Document ID to verify its authenticity</p>
            </div>
            <div className="flex gap-2 mb-4">
              <input value={verifyCode} onChange={e=>setVerifyCode(e.target.value)}
                placeholder="e.g. BMI/TRA/2024/1234"
                className="flex-1 border border-gray-200 rounded-xl px-4 py-2.5 text-sm focus:outline-none focus:ring-2 focus:ring-[#0f2044]/30"
                onKeyDown={e=>e.key==="Enter"&&verifyDoc()}/>
              <Btn onClick={verifyDoc} ic={Search}>Verify</Btn>
            </div>
            {verifyResult&&(
              verifyResult==="not_found"?(
                <div className="bg-red-50 border border-red-200 rounded-xl p-4 text-center">
                  <XCircle size={28} className="text-red-500 mx-auto mb-2"/>
                  <p className="font-bold text-red-700">Document Not Found</p>
                  <p className="text-xs text-red-500 mt-1">No record for ID: <strong>{verifyCode}</strong>. May be forged or not in system.</p>
                </div>
              ):(
                <div className={`border rounded-xl p-4 ${verifyResult.status==="revoked"?"bg-red-50 border-red-200":"bg-emerald-50 border-emerald-200"}`}>
                  <div className="flex items-center gap-3 mb-3">
                    {verifyResult.status==="revoked"?<XCircle size={26} className="text-red-500"/>:<CheckCircle size={26} className="text-emerald-500"/>}
                    <div>
                      <p className={`font-bold ${verifyResult.status==="revoked"?"text-red-700":"text-emerald-700"}`}>
                        {verifyResult.status==="revoked"?"REVOKED — INVALID DOCUMENT":"VERIFIED — AUTHENTIC DOCUMENT"}
                      </p>
                      <p className="text-xs text-gray-500">{verifyResult.docId}</p>
                    </div>
                  </div>
                  <div className="space-y-1 text-xs">
                    {[["Student",verifyResult.studentName],["Student ID",verifyResult.studentSid],
                      ["Programme",verifyResult.program],["Document",docTypeLabel(verifyResult.docType)],
                      ["GPA at Issue",verifyResult.gpa],["Classification",verifyResult.classification],
                      ["Issued At",new Date(verifyResult.issuedAt).toLocaleString("en-KE")],
                      ["Issued By",verifyResult.issuedBy],["Serial No.",verifyResult.serial]
                    ].map(([l,v])=>(
                      <div key={l} className="flex justify-between py-0.5 border-b border-white/50 last:border-0">
                        <span className="text-gray-500 w-28">{l}:</span>
                        <span className="font-semibold text-gray-800 text-right">{v}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )
            )}
            {docLog.length>0&&(
              <div className="mt-4">
                <p className="text-xs font-semibold text-gray-400 uppercase mb-2">Quick verify from log</p>
                <div className="space-y-1 max-h-36 overflow-y-auto">
                  {docLog.map(d=>(
                    <button key={d.id} onClick={()=>{setVerifyCode(d.docId);setVerifyResult(d);}}
                      className="w-full text-left text-xs flex items-center gap-2 px-3 py-2 rounded-xl hover:bg-gray-50 border border-gray-100">
                      <span className="font-mono font-bold text-[#0f2044] flex-shrink-0">{d.docId}</span>
                      <span className="text-gray-500 flex-1 truncate">{d.studentName}</span>
                      {d.status==="revoked"?<Badge s="rejected" label="Revoked"/>:<Badge s="active" label="Valid"/>}
                    </button>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>
      )}

      {/* ══ MODAL: Single Grade ══ */}
      {showGradeModal&&(
        <Modal title={`Record Grade — ${student?.name}`} onClose={()=>setShowGradeModal(false)}>
          <div className="space-y-4">
            <Sel label="Course" value={gradeForm.cid} onChange={e=>setGradeForm({...gradeForm,cid:e.target.value})}>
              <option value="">Select course...</option>
              {db.courses.map(c=><option key={c.id} value={c.id}>{c.code} — {c.name} ({c.credits} cr)</option>)}
            </Sel>
            <Input label="Semester" value={gradeForm.sem} onChange={e=>setGradeForm({...gradeForm,sem:e.target.value})} placeholder="e.g. S1/2024"/>
            <div className="grid grid-cols-2 gap-3">
              <Input label="CAT Score (max 30)" type="number" min="0" max="30" value={gradeForm.cat} onChange={e=>setGradeForm({...gradeForm,cat:e.target.value})}/>
              <Input label="Exam Score (max 70)" type="number" min="0" max="70" value={gradeForm.exam} onChange={e=>setGradeForm({...gradeForm,exam:e.target.value})}/>
            </div>
            {gradeForm.cat!==''&&gradeForm.exam!==''&&(()=>{
              const tot=+gradeForm.cat+ +gradeForm.exam;
              const {grade,pts}=calcGradeLocal(tot);
              return (
                <div className="bg-gray-50 rounded-xl p-4 grid grid-cols-3 gap-3 text-center">
                  <div><p className="text-xs text-gray-400">Total</p><p className="font-bold text-lg">{tot}/100</p></div>
                  <div><p className="text-xs text-gray-400">Grade</p><p className={`font-bold text-2xl ${GC[grade]}`}>{grade}</p></div>
                  <div><p className="text-xs text-gray-400">Points</p><p className="font-bold text-lg">{pts.toFixed(1)}</p></div>
                </div>
              );
            })()}
            <div className="flex justify-end gap-3 pt-2">
              <Btn v="sec" onClick={()=>setShowGradeModal(false)}>Cancel</Btn>
              <Btn ic={CheckCircle} onClick={saveGradeFromTranscripts} disabled={!gradeForm.cid||gradeForm.cat===''||gradeForm.exam===''}>Save Grade</Btn>
            </div>
          </div>
        </Modal>
      )}

      {/* ══ MODAL: Bulk Grade ══ */}
      {showBulkModal&&(
        <Modal title={`Bulk Grade Entry — ${student?.name}`} onClose={()=>setShowBulkModal(false)} wide>
          <div className="space-y-3">
            {bulkGrades.length===0&&<p className="text-sm text-gray-400 text-center py-8">Student not enrolled in any courses</p>}
            {bulkGrades.map((bg,i)=>(
              <div key={bg.cid} className="border border-gray-100 rounded-xl p-3">
                <div className="flex items-center gap-2 mb-2">
                  <span className="text-xs font-mono font-bold bg-[#0f2044] text-white px-2 py-0.5 rounded">{bg.code}</span>
                  <span className="text-xs font-semibold flex-1 truncate">{bg.name}</span>
                  <span className="text-xs text-gray-400">{bg.cr} cr</span>
                </div>
                <div className="grid grid-cols-3 gap-2">
                  <input placeholder="Semester" value={bg.sem}
                    onChange={e=>{const n=[...bulkGrades];n[i]={...n[i],sem:e.target.value};setBulkGrades(n);}}
                    className="border border-gray-200 rounded-lg px-2 py-1.5 text-xs focus:outline-none"/>
                  <input type="number" placeholder="CAT /30" min="0" max="30" value={bg.cat}
                    onChange={e=>{const n=[...bulkGrades];n[i]={...n[i],cat:e.target.value};setBulkGrades(n);}}
                    className="border border-gray-200 rounded-lg px-2 py-1.5 text-xs focus:outline-none"/>
                  <div className="flex items-center gap-1">
                    <input type="number" placeholder="Exam /70" min="0" max="70" value={bg.exam}
                      onChange={e=>{const n=[...bulkGrades];n[i]={...n[i],exam:e.target.value};setBulkGrades(n);}}
                      className="border border-gray-200 rounded-lg px-2 py-1.5 text-xs focus:outline-none flex-1"/>
                    {bg.cat!==''&&bg.exam!==''&&(()=>{
                      const {grade}=calcGradeLocal(+bg.cat+ +bg.exam);
                      return <span className={`text-sm font-bold w-7 text-center ${GC[grade]}`}>{grade}</span>;
                    })()}
                  </div>
                </div>
              </div>
            ))}
            <div className="flex justify-end gap-3 pt-2">
              <Btn v="sec" onClick={()=>setShowBulkModal(false)}>Cancel</Btn>
              <Btn ic={CheckCircle} onClick={saveBulkGrades}>Save All Grades</Btn>
            </div>
          </div>
        </Modal>
      )}

      {/* ══ MODAL: Email ══ */}
      {showEmailModal&&(
        <Modal title="Email Document to Student" onClose={()=>setShowEmailModal(false)}>
          {emailSent?(
            <div className="text-center py-8">
              <CheckCircle size={44} className="text-emerald-500 mx-auto mb-3"/>
              <p className="font-bold text-gray-900">Email sent!</p>
              <p className="text-sm text-gray-500 mt-1">Document emailed to <strong>{emailTo}</strong></p>
            </div>
          ):(
            <div className="space-y-4">
              <div className="bg-[#0f2044]/5 rounded-xl p-3 text-xs">
                <p className="font-semibold text-[#0f2044]">{activeDoc?.docId}</p>
                <p className="text-gray-500">{docTypeLabel(activeDoc?.docType)} · {activeDoc?.studentName}</p>
              </div>
              <Input label="Recipient Email" type="email" value={emailTo} onChange={e=>setEmailTo(e.target.value)} placeholder="student@example.com"/>
              <Textarea label="Note (optional)" value={emailNote} onChange={e=>setEmailNote(e.target.value)} placeholder="Message to include with the document..."/>
              <div className="flex justify-end gap-3">
                <Btn v="sec" onClick={()=>setShowEmailModal(false)}>Cancel</Btn>
                <Btn ic={Mail} onClick={sendEmail} disabled={!emailTo}>Send Email</Btn>
              </div>
            </div>
          )}
        </Modal>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// STUDENT PORTAL MODULE — FULLY ACTUALIZED
// ════════════════════════════════════════════════════════════════
function StudentPortal({ db }) {
  const [studentId, setStudentId] = useState(db.students.find(s=>s.status==="active")?.id || "");
  const [tab, setTab] = useState("overview");
  const [timetableView, setTimetableView] = useState("list");

  const s = db.students.find(st=>st.id===studentId);
  const grades = db.grades.filter(g=>g.sid===studentId);
  const payments = db.payments.filter(p=>p.sid===studentId);
  const borrowedBooks = db.borrows.filter(b=>b.sid===studentId&&b.status!=="returned");
  const myCourses = db.courses.filter(c=>c.enrolled.includes(studentId));
  const myExams = db.exams.filter(e=>myCourses.some(c=>c.id===e.cid));
  const gpa = grades.length > 0 ? (grades.reduce((a,g)=>a+(g.pts*g.cr),0)/grades.reduce((a,g)=>a+g.cr,0)).toFixed(2) : "N/A";
  const totalCredits = grades.reduce((a,g)=>a+g.cr,0);
  const balance = payments.filter(p=>p.status!=="paid").reduce((a,p)=>a+p.amount,0);
  const paidTotal = payments.filter(p=>p.status==="paid").reduce((a,p)=>a+p.amount,0);
  const classification = +gpa>=3.6?"First Class":+gpa>=3.2?"Second Class Upper":+gpa>=2.7?"Second Class Lower":gpa==="N/A"?"—":"Pass";

  // Days for timetable
  const DAYS = ["Monday","Tuesday","Wednesday","Thursday","Friday"];

  if(!s) return <div className="text-center py-20 text-gray-400">No active students found</div>;

  return (
    <div>
      {/* Portal Header */}
      <div className="rounded-2xl text-white mb-6 overflow-hidden" style={{background:"linear-gradient(135deg,#0f2044 0%,#1a3a6e 70%,#c9a84c 100%)"}}>
        <div className="p-5">
          <div className="flex items-center justify-between flex-wrap gap-3 mb-4">
            <div className="flex items-center gap-4">
              <Avatar name={s.name} sz="lg" />
              <div>
                <h2 className="text-lg font-bold">{s.name}</h2>
                <p className="text-white/70 text-sm font-mono">{s.sid}</p>
                <p className="text-white/70 text-xs">{s.program} · Year {s.year}, Semester {s.sem}</p>
                <p className="text-white/50 text-xs mt-0.5">{s.email}</p>
              </div>
            </div>
            <div className="flex flex-col items-end gap-2">
              <span className="text-white/60 text-xs mb-1">Switch student:</span>
              <select value={studentId} onChange={e=>setStudentId(e.target.value)}
                className="bg-white/15 border border-white/25 text-white text-xs rounded-xl px-3 py-2 focus:outline-none">
                {db.students.filter(st=>st.status==="active").map(st=><option key={st.id} value={st.id} className="text-gray-900">{st.name}</option>)}
              </select>
              <Badge s={s.status} />
            </div>
          </div>

          {/* Quick stats bar */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {[
              ["GPA", gpa, gpa!=="N/A"&&+gpa>=3.5?"text-emerald-300":gpa!=="N/A"&&+gpa>=3.0?"text-blue-200":"text-white"],
              ["Courses", myCourses.length+" enrolled", "text-white"],
              ["Balance", balance>0?`KES ${balance.toLocaleString()}`:"Cleared", balance>0?"text-red-300":"text-emerald-300"],
              ["Books Out", borrowedBooks.length+" borrowed", borrowedBooks.some(b=>b.status==="overdue")?"text-red-300":"text-white"],
            ].map(([l,v,c])=>(
              <div key={l} className="bg-white/10 rounded-xl p-3 text-center">
                <p className={`text-base font-bold ${c}`}>{v}</p>
                <p className="text-white/50 text-xs">{l}</p>
              </div>
            ))}
          </div>
        </div>

        {/* Alert banners */}
        {balance > 0 && (
          <div className="bg-red-500/80 px-5 py-2 flex items-center gap-2">
            <AlertTriangle size={14} className="text-white flex-shrink-0" />
            <p className="text-white text-xs font-semibold">Outstanding fee balance of KES {balance.toLocaleString()}. Please settle to avoid academic restrictions.</p>
          </div>
        )}
        {borrowedBooks.some(b=>b.status==="overdue") && (
          <div className="bg-amber-500/80 px-5 py-2 flex items-center gap-2">
            <AlertTriangle size={14} className="text-white flex-shrink-0" />
            <p className="text-white text-xs font-semibold">You have overdue library books. Please return them to avoid fines.</p>
          </div>
        )}
      </div>

      {/* Tabs */}
      <div className="flex gap-1 mb-5 bg-gray-100 p-1 rounded-xl w-fit overflow-x-auto">
        {[["overview","Overview"],["courses","My Courses"],["timetable","Timetable"],["grades","Grades"],["fees","Fees & Payments"],["exams","Exams"],["library","Library"]].map(([t,l])=>(
          <button key={t} onClick={()=>setTab(t)}
            className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all whitespace-nowrap ${tab===t?"bg-white shadow text-[#0f2044]":"text-gray-500 hover:text-gray-700"}`}>{l}</button>
        ))}
      </div>

      {/* ── OVERVIEW TAB ── */}
      {tab==="overview" && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-4">
          {/* Personal Info */}
          <div className="bg-white rounded-2xl border border-gray-100 p-5 shadow-sm">
            <h3 className="font-bold text-gray-900 text-sm mb-4 flex items-center gap-2"><User size={14} className="text-[#0f2044]"/>Personal Information</h3>
            <div className="space-y-3 text-sm">
              {[[Mail,"Email",s.email],[Phone,"Phone",s.phone],[MapPin,"Address",s.address||"—"],[Globe,"Nationality",s.nationality||"Kenyan"],["dob","Date of Birth",s.dob||"—"],["guardian","Guardian",s.guardian||"—"],["gphone","Guardian Contact",s.gPhone||"—"]].map(([Icon,label,val],i)=>(
                <div key={i} className="flex gap-3">
                  <div className="w-6 flex-shrink-0 flex items-start pt-0.5">
                    {typeof Icon === "string" ? <span className="w-4 h-4 rounded-full bg-gray-200 flex items-center justify-center text-gray-500 text-xs">·</span> : <Icon size={13} className="text-gray-400"/>}
                  </div>
                  <div>
                    <p className="text-xs text-gray-400 leading-none">{label}</p>
                    <p className="text-xs font-semibold text-gray-700 mt-0.5">{val||"—"}</p>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Academic Summary */}
          <div className="bg-white rounded-2xl border border-gray-100 p-5 shadow-sm">
            <h3 className="font-bold text-gray-900 text-sm mb-4 flex items-center gap-2"><GraduationCap size={14} className="text-[#0f2044]"/>Academic Standing</h3>
            <div className="text-center mb-4">
              <div className="w-24 h-24 rounded-full mx-auto mb-3 flex items-center justify-center relative"
                style={{background:`conic-gradient(#c9a84c ${Math.min((+gpa/4)*100,100)}%, #e5e7eb 0%)`}}>
                <div className="w-16 h-16 bg-white rounded-full flex items-center justify-center shadow-inner">
                  <span className="text-[#0f2044] text-xl font-bold">{gpa}</span>
                </div>
              </div>
              <p className="text-xs text-gray-500">Cumulative GPA / 4.0</p>
              <p className="text-sm font-bold text-[#c9a84c] mt-1">{classification}</p>
            </div>
            <div className="space-y-2 text-xs">
              {[
                ["Credits Earned", totalCredits.toString()],
                ["Courses Completed", grades.length.toString()],
                ["Program", s.program],
                ["Department", s.dept],
                ["Admitted", s.admitted||"—"],
              ].map(([l,v])=>(
                <div key={l} className="flex justify-between py-1 border-b border-gray-50 last:border-0">
                  <span className="text-gray-400">{l}</span>
                  <span className="font-semibold text-gray-700">{v}</span>
                </div>
              ))}
            </div>
          </div>

          {/* Notices & Upcoming */}
          <div className="space-y-4">
            <div className="bg-white rounded-2xl border border-gray-100 p-5 shadow-sm">
              <h3 className="font-bold text-gray-900 text-sm mb-3 flex items-center gap-2"><Bell size={14} className="text-[#0f2044]"/>Notices</h3>
              <div className="space-y-2">
                {myExams.filter(e=>e.status==="upcoming").length > 0 ? (
                  myExams.filter(e=>e.status==="upcoming").slice(0,3).map(e=>(
                    <div key={e.id} className="bg-blue-50 border border-blue-100 rounded-xl p-3">
                      <p className="text-xs font-bold text-blue-800">{e.type}: {e.code}</p>
                      <p className="text-xs text-blue-600">{e.date} at {e.time} · {e.venue}</p>
                    </div>
                  ))
                ) : <p className="text-xs text-gray-400 italic">No upcoming exams</p>}
                {balance > 0 && (
                  <div className="bg-red-50 border border-red-100 rounded-xl p-3">
                    <p className="text-xs font-bold text-red-700">Fee Balance Due</p>
                    <p className="text-xs text-red-500">KES {balance.toLocaleString()} outstanding</p>
                  </div>
                )}
                {borrowedBooks.length > 0 && (
                  <div className="bg-amber-50 border border-amber-100 rounded-xl p-3">
                    <p className="text-xs font-bold text-amber-700">{borrowedBooks.length} Book{borrowedBooks.length>1?"s":""} Borrowed</p>
                    <p className="text-xs text-amber-500">Return by due dates to avoid fines</p>
                  </div>
                )}
              </div>
            </div>
            <div className="bg-white rounded-2xl border border-gray-100 p-5 shadow-sm">
              <h3 className="font-bold text-gray-900 text-sm mb-3">This Semester</h3>
              <div className="grid grid-cols-3 gap-2 text-center">
                {[["Courses",myCourses.length,"bg-blue-50 text-blue-700"],["Exams",myExams.length,"bg-purple-50 text-purple-700"],["Credits",myCourses.reduce((a,c)=>a+c.credits,0),"bg-[#c9a84c]/10 text-amber-700"]].map(([l,v,c])=>(
                  <div key={l} className={`${c} rounded-xl p-2`}>
                    <p className="text-lg font-bold">{v}</p>
                    <p className="text-xs">{l}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </div>
      )}

      {/* ── COURSES TAB ── */}
      {tab==="courses" && (
        <div>
          <p className="text-sm text-gray-500 mb-4">{myCourses.length} course{myCourses.length!==1?"s":""} enrolled this semester</p>
          {myCourses.length === 0 ? (
            <div className="text-center py-16 text-gray-400">
              <BookOpen size={40} className="mx-auto mb-3 opacity-30" />
              <p className="font-semibold">No courses enrolled this semester</p>
              <p className="text-sm mt-1">Contact the Registrar's Office for registration</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
              {myCourses.map(c=>{
                const cGrade = grades.find(g=>g.cid===c.id);
                return (
                  <div key={c.id} className="bg-white rounded-2xl border border-gray-100 p-5 shadow-sm hover:shadow-md transition-shadow">
                    <div className="flex items-start justify-between mb-3">
                      <div>
                        <div className="flex items-center gap-2 mb-1">
                          <span className="text-xs font-bold font-mono bg-[#0f2044] text-white px-2 py-0.5 rounded">{c.code}</span>
                          <span className="text-xs text-gray-400">{c.credits} credits</span>
                          <span className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded">{c.dept}</span>
                        </div>
                        <h4 className="font-bold text-gray-900">{c.name}</h4>
                        <p className="text-xs text-gray-500 mt-0.5">{c.faculty}</p>
                      </div>
                      {cGrade && <span className={`text-xl font-bold ${GC[cGrade.grade]||"text-gray-600"}`}>{cGrade.grade}</span>}
                    </div>
                    <p className="text-xs text-gray-500 bg-gray-50 rounded-lg px-3 py-2 mb-3">{c.desc}</p>
                    <div className="flex gap-4 text-xs text-gray-500 flex-wrap">
                      <span className="flex items-center gap-1"><Clock size={11}/>{c.schedule}</span>
                      <span className="flex items-center gap-1"><MapPin size={11}/>{c.room}</span>
                      <span className="flex items-center gap-1"><Users size={11}/>{c.enrolled.length}/{c.max} students</span>
                    </div>
                    {!cGrade && (
                      <div className="mt-3 text-xs text-amber-600 bg-amber-50 rounded-lg px-3 py-1.5 flex items-center gap-1">
                        <Clock size={11}/>Grade pending
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          )}
        </div>
      )}

      {/* ── TIMETABLE TAB ── */}
      {tab==="timetable" && (
        <div>
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-bold text-gray-800">Weekly Timetable — Semester {s.sem}, {new Date().getFullYear()}</h3>
            <div className="flex gap-1 bg-gray-100 p-1 rounded-lg">
              {[["list","List"],["grid","Grid"]].map(([v,l])=>(
                <button key={v} onClick={()=>setTimetableView(v)}
                  className={`px-3 py-1 rounded text-xs font-semibold ${timetableView===v?"bg-white shadow text-[#0f2044]":"text-gray-500"}`}>{l}</button>
              ))}
            </div>
          </div>

          {timetableView==="list" ? (
            <div className="space-y-3">
              {DAYS.map(day=>{
                const dayClasses = myCourses.filter(c=>c.schedule&&c.schedule.toLowerCase().includes(day.toLowerCase().slice(0,3)));
                return (
                  <div key={day} className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
                    <div className={`px-4 py-2 text-xs font-bold uppercase tracking-wide ${dayClasses.length>0?"bg-[#0f2044] text-white":"bg-gray-50 text-gray-400"}`}>{day}</div>
                    {dayClasses.length === 0 ? (
                      <p className="text-xs text-gray-300 px-4 py-3 italic">No classes</p>
                    ) : dayClasses.map(c=>(
                      <div key={c.id} className="flex items-center gap-4 px-4 py-3 border-b border-gray-50 last:border-0">
                        <div className="w-24 text-xs font-mono font-bold text-gray-600 flex-shrink-0">{c.schedule.split(" ").slice(-1)[0]||"—"}</div>
                        <span className="text-xs font-bold font-mono bg-[#0f2044] text-white px-2 py-0.5 rounded flex-shrink-0">{c.code}</span>
                        <div className="flex-1 min-w-0">
                          <p className="text-sm font-semibold text-gray-900 truncate">{c.name}</p>
                          <p className="text-xs text-gray-400">{c.faculty}</p>
                        </div>
                        <span className="text-xs text-gray-500 flex-shrink-0 flex items-center gap-1"><MapPin size={10}/>{c.room}</span>
                      </div>
                    ))}
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-x-auto">
              <table className="w-full min-w-[600px]">
                <thead>
                  <tr className="bg-[#0f2044]">
                    <th className="text-left px-4 py-3 text-xs font-bold text-white/70 uppercase w-20">Time</th>
                    {DAYS.map(d=><th key={d} className="text-left px-3 py-3 text-xs font-bold text-white uppercase">{d.slice(0,3)}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {["07:00","08:00","09:00","10:00","11:00","12:00","13:00","14:00","15:00","16:00"].map(time=>(
                    <tr key={time} className="border-b border-gray-50">
                      <td className="px-4 py-3 text-xs font-mono text-gray-400 border-r border-gray-100">{time}</td>
                      {DAYS.map(day=>{
                        const match = myCourses.find(c=>c.schedule&&c.schedule.toLowerCase().includes(day.toLowerCase().slice(0,3))&&c.schedule.includes(time));
                        return (
                          <td key={day} className="px-2 py-1.5 text-xs">
                            {match ? (
                              <div className="bg-[#0f2044]/10 border border-[#0f2044]/20 rounded-lg px-2 py-1.5">
                                <p className="font-bold text-[#0f2044] text-xs">{match.code}</p>
                                <p className="text-gray-500 text-xs truncate">{match.room}</p>
                              </div>
                            ) : null}
                          </td>
                        );
                      })}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* ── GRADES TAB ── */}
      {tab==="grades" && (
        <div className="space-y-4">
          {/* GPA Summary */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            {[
              ["Current GPA", gpa, "text-[#0f2044]"],
              ["Classification", classification, "text-[#c9a84c]"],
              ["Total Credits", totalCredits.toString(), "text-gray-800"],
              ["Courses Graded", grades.length.toString(), "text-gray-800"],
            ].map(([l,v,c])=>(
              <div key={l} className="bg-white rounded-2xl border border-gray-100 p-4 shadow-sm text-center">
                <p className={`text-xl font-bold ${c}`}>{v}</p>
                <p className="text-xs text-gray-400 mt-0.5">{l}</p>
              </div>
            ))}
          </div>

          {grades.length === 0 ? (
            <div className="text-center py-16 text-gray-400 bg-white rounded-2xl border border-gray-100 shadow-sm">
              <BarChart3 size={40} className="mx-auto mb-3 opacity-30" />
              <p className="font-semibold">No grades available yet</p>
              <p className="text-sm mt-1">Grades will appear here once your faculty records them</p>
            </div>
          ) : (
            <div className="bg-white rounded-2xl border border-gray-100 shadow-sm overflow-hidden">
              <div className="p-4 border-b border-gray-50 flex justify-between items-center">
                <h3 className="font-bold text-gray-900 text-sm">Academic Record</h3>
                <span className={`text-sm font-bold px-3 py-1 rounded-lg ${+gpa>=3.5?"bg-emerald-50 text-emerald-700":+gpa>=3.0?"bg-blue-50 text-blue-700":"bg-amber-50 text-amber-700"}`}>CGPA: {gpa}</span>
              </div>
              <table className="w-full">
                <THead cols={["Course","Semester","CAT /30","Exam /70","Total /100","Grade","Points","Credits"]} />
                <tbody className="divide-y divide-gray-50">
                  {grades.map(g=>(
                    <tr key={g.id} className="hover:bg-gray-50 transition-colors">
                      <td className="px-4 py-3">
                        <p className="text-xs font-mono font-bold text-[#0f2044]">{g.code}</p>
                        <p className="text-xs text-gray-500 mt-0.5">{g.name}</p>
                      </td>
                      <td className="px-4 py-3 text-xs text-gray-500">{g.sem}</td>
                      <td className="px-4 py-3 text-sm text-gray-700">{g.cat}</td>
                      <td className="px-4 py-3 text-sm text-gray-700">{g.exam}</td>
                      <td className="px-4 py-3">
                        <div>
                          <span className="text-sm font-bold text-gray-900">{g.total}</span>
                          <div className="w-16 h-1 bg-gray-100 rounded-full mt-1 overflow-hidden">
                            <div className="h-full rounded-full" style={{width:`${g.total}%`,background:g.total>=70?"#10b981":g.total>=55?"#3b82f6":"#f59e0b"}}/>
                          </div>
                        </div>
                      </td>
                      <td className="px-4 py-3"><span className={`text-xl font-bold ${GC[g.grade]||"text-gray-600"}`}>{g.grade}</span></td>
                      <td className="px-4 py-3 text-sm font-bold text-gray-600">{g.pts.toFixed(1)}</td>
                      <td className="px-4 py-3 text-sm text-gray-600">{g.cr}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>
      )}

      {/* ── FEES TAB ── */}
      {tab==="fees" && (
        <div className="space-y-4">
          {/* Fee summary */}
          <div className="grid grid-cols-3 gap-3">
            <div className="bg-emerald-50 border border-emerald-200 rounded-2xl p-4 text-center">
              <p className="text-xs font-bold text-emerald-600 uppercase">Total Paid</p>
              <p className="text-xl font-bold text-emerald-700 mt-1">KES {paidTotal.toLocaleString()}</p>
              <p className="text-xs text-emerald-500">{payments.filter(p=>p.status==="paid").length} payments</p>
            </div>
            <div className={`border rounded-2xl p-4 text-center ${balance>0?"bg-red-50 border-red-200":"bg-gray-50 border-gray-200"}`}>
              <p className={`text-xs font-bold uppercase ${balance>0?"text-red-600":"text-gray-500"}`}>Outstanding</p>
              <p className={`text-xl font-bold mt-1 ${balance>0?"text-red-700":"text-gray-600"}`}>{balance>0?`KES ${balance.toLocaleString()}`:"KES 0"}</p>
              <p className={`text-xs ${balance>0?"text-red-500":"text-gray-400"}`}>{balance>0?"Action required":"Fully cleared"}</p>
            </div>
            <div className="bg-[#0f2044]/5 border border-[#0f2044]/20 rounded-2xl p-4 text-center">
              <p className="text-xs font-bold text-[#0f2044] uppercase">Total Billed</p>
              <p className="text-xl font-bold text-[#0f2044] mt-1">KES {payments.reduce((a,p)=>a+p.amount,0).toLocaleString()}</p>
              <p className="text-xs text-gray-500">{payments.length} records</p>
            </div>
          </div>

          {payments.length === 0 ? (
            <div className="text-center py-16 text-gray-400 bg-white rounded-2xl border border-gray-100 shadow-sm">
              <CreditCard size={40} className="mx-auto mb-3 opacity-30" />
              <p className="font-semibold">No payment records found</p>
            </div>
          ) : (
            <div className="space-y-3">
              {payments.map(p=>(
                <div key={p.id} className={`bg-white rounded-2xl border p-5 shadow-sm ${p.status==="overdue"?"border-red-200 bg-red-50/30":p.status==="paid"?"border-emerald-200":"border-gray-100"}`}>
                  <div className="flex items-center justify-between flex-wrap gap-2">
                    <div>
                      <p className="font-bold text-gray-900">{p.type} — {p.semester}</p>
                      <p className="text-xs text-gray-500 font-mono mt-0.5">Ref: {p.ref}</p>
                    </div>
                    <div className="text-right">
                      <p className="font-bold text-gray-900 text-lg">KES {p.amount.toLocaleString()}</p>
                      <Badge s={p.status} />
                    </div>
                  </div>
                  <div className="flex gap-6 mt-3 text-xs text-gray-500 border-t border-gray-100 pt-3">
                    <span className="flex items-center gap-1"><Calendar size={11}/>Due: {p.due}</span>
                    {p.paid && <span className="flex items-center gap-1 text-emerald-500"><CheckCircle size={11}/>Paid: {p.paid}</span>}
                    {p.status==="overdue" && <span className="text-red-500 font-semibold flex items-center gap-1"><AlertCircle size={11}/>OVERDUE — Contact Finance Office</span>}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* ── EXAMS TAB ── */}
      {tab==="exams" && (
        <div className="space-y-4">
          <p className="text-sm text-gray-500">{myExams.length} exam{myExams.length!==1?"s":""} scheduled for your courses</p>
          {myExams.length === 0 ? (
            <div className="text-center py-16 text-gray-400 bg-white rounded-2xl border border-gray-100 shadow-sm">
              <Calendar size={40} className="mx-auto mb-3 opacity-30"/>
              <p className="font-semibold">No exams scheduled yet</p>
            </div>
          ) : (
            myExams.map(e=>{
              const course = db.courses.find(c=>c.id===e.cid);
              return (
                <div key={e.id} className={`bg-white rounded-2xl border shadow-sm p-5 flex items-center gap-5 ${e.status==="upcoming"?"border-blue-200":"border-gray-100"}`}>
                  <div className={`p-3 rounded-xl flex-shrink-0 ${e.status==="upcoming"?"bg-blue-100":e.status==="completed"?"bg-emerald-100":"bg-amber-100"}`}>
                    <Calendar size={20} className={e.status==="upcoming"?"text-blue-600":e.status==="completed"?"text-emerald-600":"text-amber-600"}/>
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center gap-2 mb-0.5">
                      <span className="text-xs font-bold font-mono bg-gray-100 px-2 py-0.5 rounded text-gray-700">{e.code}</span>
                      <span className="text-xs font-semibold text-gray-500">{e.type}</span>
                    </div>
                    <h4 className="font-bold text-gray-900">{e.cname}</h4>
                    <div className="flex flex-wrap gap-4 mt-1 text-xs text-gray-500">
                      <span className="flex items-center gap-1"><Calendar size={11}/>{e.date} at {e.time}</span>
                      <span className="flex items-center gap-1"><Clock size={11}/>{e.dur} minutes</span>
                      <span className="flex items-center gap-1"><MapPin size={11}/>{e.venue}</span>
                      <span>Max: {e.max} marks</span>
                    </div>
                  </div>
                  <div className="flex-shrink-0">
                    <Badge s={e.status} />
                    {e.status==="upcoming" && (
                      <p className="text-xs text-blue-500 mt-1 text-right">Prepare!</p>
                    )}
                  </div>
                </div>
              );
            })
          )}
        </div>
      )}

      {/* ── LIBRARY TAB ── */}
      {tab==="library" && (
        <div className="space-y-4">
          {/* Summary */}
          <div className="grid grid-cols-3 gap-3">
            {[
              ["Books Borrowed", borrowedBooks.filter(b=>b.status==="borrowed").length, "bg-blue-50 border-blue-200 text-blue-700"],
              ["Overdue", borrowedBooks.filter(b=>b.status==="overdue").length, "bg-red-50 border-red-200 text-red-700"],
              ["All Time", db.borrows.filter(b=>b.sid===studentId).length, "bg-gray-50 border-gray-200 text-gray-700"],
            ].map(([l,v,c])=>(
              <div key={l} className={`border rounded-2xl p-4 text-center ${c}`}>
                <p className="text-2xl font-bold">{v}</p>
                <p className="text-xs font-semibold mt-0.5">{l}</p>
              </div>
            ))}
          </div>

          <h4 className="font-bold text-gray-700 text-sm">Currently Borrowed</h4>
          {borrowedBooks.length === 0 ? (
            <div className="text-center py-12 text-gray-400 bg-white rounded-2xl border border-gray-100 shadow-sm">
              <Library size={36} className="mx-auto mb-3 opacity-30"/>
              <p className="font-semibold">No books currently borrowed</p>
              <p className="text-sm mt-1">Visit the library to borrow books for your studies</p>
            </div>
          ) : borrowedBooks.map(b=>{
            const daysUntilDue = Math.ceil((new Date(b.due)-new Date())/(1000*60*60*24));
            return (
              <div key={b.id} className={`bg-white rounded-2xl border p-5 shadow-sm ${b.status==="overdue"?"border-red-200":"border-gray-100"}`}>
                <div className="flex items-start justify-between gap-3">
                  <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                      <BookMarked size={14} className={b.status==="overdue"?"text-red-500":"text-[#0f2044]"}/>
                      <p className="font-bold text-gray-900 text-sm">{b.btitle}</p>
                    </div>
                    <div className="flex flex-wrap gap-4 text-xs text-gray-500 mt-2">
                      <span>Borrowed: {b.bdate}</span>
                      <span className={b.status==="overdue"?"text-red-500 font-semibold":"font-semibold"}>Due: {b.due}</span>
                      {b.status!=="overdue" && daysUntilDue >= 0 && <span className={daysUntilDue<=3?"text-amber-500 font-semibold":""}>({daysUntilDue} days remaining)</span>}
                      {b.status==="overdue" && <span className="text-red-500 font-bold">OVERDUE — Return immediately!</span>}
                    </div>
                  </div>
                  <Badge s={b.status} />
                </div>
              </div>
            );
          })}

          {/* Full borrow history */}
          {db.borrows.filter(b=>b.sid===studentId&&b.status==="returned").length > 0 && (
            <div>
              <h4 className="font-bold text-gray-500 text-sm mb-2">Return History</h4>
              {db.borrows.filter(b=>b.sid===studentId&&b.status==="returned").map(b=>(
                <div key={b.id} className="bg-gray-50 rounded-xl border border-gray-100 p-3 mb-2 flex items-center justify-between">
                  <div>
                    <p className="text-xs font-semibold text-gray-700">{b.btitle}</p>
                    <p className="text-xs text-gray-400">Borrowed: {b.bdate} · Returned: {b.rdate}</p>
                  </div>
                  <Badge s="returned" />
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// NAV CONFIG
// ════════════════════════════════════════════════════════════════
const NAV = [
  { id:"dashboard",   label:"Dashboard",     icon:LayoutDashboard },
  { id:"admissions",  label:"Admissions",    icon:ClipboardList },
  { id:"students",    label:"Students",      icon:Users },
  { id:"courses",     label:"Courses",       icon:BookOpen },
  { id:"finance",     label:"Finance",       icon:CreditCard },
  { id:"library",     label:"Library",       icon:Library },
  { id:"exams",       label:"Exams & Grades",icon:Award },
  { id:"transcripts", label:"Transcripts",   icon:FileText },
  { id:"portal",      label:"Student Portal",icon:User },
];

// ════════════════════════════════════════════════════════════════
// TOP NAV (replaces broken sidebar — works in narrow viewports)
// ════════════════════════════════════════════════════════════════
function TopNav({ active, setActive }) {
  const [menuOpen, setMenuOpen] = useState(false);
  const current = NAV.find(n => n.id === active);

  return (
    <div style={{position:"relative", zIndex:100}}>
      {/* ── Brand + hamburger bar ── */}
      <div style={{
        background:"#0f2044",
        display:"flex", alignItems:"center", justifyContent:"space-between",
        padding:"10px 14px", gap:10, flexShrink:0
      }}>
        {/* Logo */}
        <div style={{display:"flex", alignItems:"center", gap:10}}>
          <div style={{
            width:32, height:32, background:"#c9a84c", borderRadius:8,
            display:"flex", alignItems:"center", justifyContent:"center", flexShrink:0
          }}>
            <GraduationCap size={18} color="white" />
          </div>
          <div>
            <div style={{color:"white", fontWeight:700, fontSize:13, lineHeight:"1.2"}}>BMI University</div>
            <div style={{color:"rgba(255,255,255,0.45)", fontSize:10}}>Management System</div>
          </div>
        </div>

        {/* Current page label + hamburger */}
        <div style={{display:"flex", alignItems:"center", gap:10}}>
          <div style={{
            display:"flex", alignItems:"center", gap:6,
            background:"rgba(255,255,255,0.12)", borderRadius:8,
            padding:"5px 10px"
          }}>
            {current && <current.icon size={13} color="rgba(255,255,255,0.8)" />}
            <span style={{color:"white", fontSize:12, fontWeight:600}}>{current?.label}</span>
          </div>
          <button
            onClick={() => setMenuOpen(o => !o)}
            style={{
              background: menuOpen ? "rgba(255,255,255,0.2)" : "rgba(255,255,255,0.1)",
              border:"none", borderRadius:8, padding:"7px 10px", cursor:"pointer",
              display:"flex", alignItems:"center", gap:6, color:"white"
            }}
          >
            <span style={{fontSize:11, fontWeight:700, color:"rgba(255,255,255,0.9)"}}>MENU</span>
            <Settings size={14} color="rgba(255,255,255,0.8)" />
          </button>
        </div>
      </div>

      {/* ── Dropdown menu ── */}
      {menuOpen && (
        <div style={{
          position:"absolute", top:"100%", left:0, right:0,
          background:"#0f2044",
          borderTop:"1px solid rgba(255,255,255,0.1)",
          boxShadow:"0 8px 32px rgba(0,0,0,0.4)",
          zIndex:200
        }}>
          <div style={{padding:"8px"}}>
            {/* 3-column grid of nav items */}
            <div style={{display:"grid", gridTemplateColumns:"1fr 1fr 1fr", gap:4}}>
              {NAV.map(n => (
                <button
                  key={n.id}
                  onClick={() => { setActive(n.id); setMenuOpen(false); }}
                  style={{
                    background: active === n.id ? "rgba(201,168,76,0.25)" : "rgba(255,255,255,0.05)",
                    border: active === n.id ? "1px solid rgba(201,168,76,0.5)" : "1px solid transparent",
                    borderRadius:10, padding:"10px 8px", cursor:"pointer",
                    display:"flex", flexDirection:"column", alignItems:"center", gap:6,
                    transition:"all 0.15s"
                  }}
                  onMouseEnter={e => { if(active!==n.id) e.currentTarget.style.background="rgba(255,255,255,0.1)"; }}
                  onMouseLeave={e => { if(active!==n.id) e.currentTarget.style.background="rgba(255,255,255,0.05)"; }}
                >
                  <div style={{
                    width:36, height:36, borderRadius:10,
                    background: active === n.id ? "#c9a84c" : "rgba(255,255,255,0.1)",
                    display:"flex", alignItems:"center", justifyContent:"center"
                  }}>
                    <n.icon size={17} color="white" />
                  </div>
                  <span style={{
                    color: active === n.id ? "#c9a84c" : "rgba(255,255,255,0.85)",
                    fontSize:10, fontWeight:600, textAlign:"center", lineHeight:"1.2"
                  }}>{n.label}</span>
                </button>
              ))}
            </div>

            {/* Admin footer */}
            <div style={{
              marginTop:10, padding:"10px 12px",
              borderTop:"1px solid rgba(255,255,255,0.08)",
              display:"flex", alignItems:"center", gap:10
            }}>
              <div style={{
                width:30, height:30, background:"#c9a84c", borderRadius:"50%",
                display:"flex", alignItems:"center", justifyContent:"center", flexShrink:0
              }}>
                <User size={14} color="white" />
              </div>
              <div>
                <div style={{color:"white", fontSize:11, fontWeight:600}}>Admin User</div>
                <div style={{color:"rgba(255,255,255,0.4)", fontSize:10}}>Registrar's Office</div>
              </div>
              <button onClick={() => setMenuOpen(false)} style={{
                marginLeft:"auto", background:"none", border:"none", cursor:"pointer",
                color:"rgba(255,255,255,0.5)", fontSize:18, lineHeight:1, padding:"0 4px"
              }}>×</button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

// ════════════════════════════════════════════════════════════════
// MAIN APP
// ════════════════════════════════════════════════════════════════
export default function BMIUniversity() {
  const [db, setDb] = useState(null);
  const [active, setActive] = useState("dashboard");
  const [toast, setToast] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const load = async () => {
      try {
        const stored = await window.storage.get("bmi_db");
        if (stored?.value) setDb(JSON.parse(stored.value));
        else setDb(SEED);
      } catch { setDb(SEED); }
      setLoading(false);
    };
    load();
  }, []);

  useEffect(() => {
    if (!db) return;
    const save = async () => {
      try { await window.storage.set("bmi_db", JSON.stringify(db)); } catch {}
    };
    const t = setTimeout(save, 500);
    return () => clearTimeout(t);
  }, [db]);

  const notify = (msg, type="success") => {
    setToast({ msg, type });
    setTimeout(() => setToast(null), 3000);
  };

  if (loading) return (
    <div style={{height:"100vh", display:"flex", alignItems:"center", justifyContent:"center", background:"#0f2044"}}>
      <div style={{textAlign:"center", color:"white"}}>
        <GraduationCap size={48} color="#c9a84c" style={{margin:"0 auto 16px"}} />
        <p style={{fontWeight:700, fontSize:18}}>BMI University</p>
        <p style={{color:"rgba(255,255,255,0.5)", fontSize:13, marginTop:4}}>Loading system...</p>
      </div>
    </div>
  );

  return (
    <div style={{
      display:"flex", flexDirection:"column", height:"100vh",
      background:"#f0f4f8", fontFamily:"'DM Sans', system-ui, sans-serif",
      overflow:"hidden"
    }}>
      <style>{`@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');`}</style>

      {/* Top Navigation */}
      <TopNav active={active} setActive={setActive} />

      {/* Main Content */}
      <div style={{flex:1, overflowY:"auto", padding:"16px"}}>
        {active==="dashboard"   && <Dashboard db={db} setMod={setActive} />}
        {active==="admissions"  && <Admissions db={db} setDb={setDb} notify={notify} />}
        {active==="students"    && <Students db={db} setDb={setDb} notify={notify} />}
        {active==="courses"     && <Courses db={db} setDb={setDb} notify={notify} />}
        {active==="finance"     && <Finance db={db} setDb={setDb} notify={notify} />}
        {active==="library"     && <LibraryModule db={db} setDb={setDb} notify={notify} />}
        {active==="exams"       && <ExamsGrades db={db} setDb={setDb} notify={notify} />}
        {active==="transcripts" && <Transcripts db={db} />}
        {active==="portal"      && <StudentPortal db={db} />}
      </div>

      {/* Toast */}
      {toast && (
        <div style={{
          position:"fixed", bottom:20, right:20, zIndex:9999,
          display:"flex", alignItems:"center", gap:10,
          padding:"12px 16px", borderRadius:12,
          background: toast.type==="success"?"#10b981":toast.type==="error"?"#ef4444":"#0f2044",
          color:"white", fontSize:13, fontWeight:600,
          boxShadow:"0 8px 24px rgba(0,0,0,0.25)"
        }}>
          {toast.type==="success" ? <CheckCircle size={16}/> : <AlertCircle size={16}/>}
          {toast.msg}
        </div>
      )}
    </div>
  );
}
