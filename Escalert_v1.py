import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
import json

class D365SLAManager:
    def __init__(self, root):
        self.root = root
        self.root.title("D365 SLA Configuration Manager")
        self.root.geometry("1200x800")
        self.root.configure(bg="#f0f0f0")
        
        # Sample data storage
        self.sla_policies = []
        self.cases = []
        self.sla_kpi_instances = []
        
        # Initialize sample data
        self.init_sample_data()
        
        # Create main notebook for tabs
        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_step1_tab()
        self.create_step2_tab()
        self.create_step3_tab()
        self.create_dashboard_tab()
        
    def init_sample_data(self):
        """Initialize sample SLA policies and cases"""
        self.sla_policies = [
            {"type": "Standard", "timeframe": "24 hours", "status": "Active"},
            {"type": "Premium", "timeframe": "8 hours", "status": "Active"},
            {"type": "VIP", "timeframe": "4 hours", "status": "Active"}
        ]
        
        self.cases = [
            {
                "case_number": "CAS-001-2024",
                "priority": "High",
                "customer": "Acme Corp",
                "engineer": "John Smith",
                "created_date": datetime.now() - timedelta(hours=2),
                "sla_status": "In Progress"
            },
            {
                "case_number": "CAS-002-2024",
                "priority": "Critical",
                "customer": "TechStart Inc",
                "engineer": "Sarah Johnson",
                "created_date": datetime.now() - timedelta(hours=20),
                "sla_status": "Nearing Non-compliance"
            },
            {
                "case_number": "CAS-003-2024",
                "priority": "Medium",
                "customer": "Global Services",
                "engineer": "Mike Davis",
                "created_date": datetime.now() - timedelta(hours=30),
                "sla_status": "Non-compliant"
            }
        ]
        
    def create_step1_tab(self):
        """Step 1: Analyze Current D365 Configuration"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Step 1: D365 Configuration")
        
        # Title
        title = tk.Label(frame, text="Analyze Current D365 Configuration", 
                        font=("Arial", 16, "bold"), bg="white", pady=10)
        title.pack(fill=tk.X)
        
        # Action section
        action_frame = ttk.LabelFrame(frame, text="Actions", padding=10)
        action_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Navigation info
        nav_text = "Navigate to: Settings > Service Management > Service Level Agreements"
        tk.Label(action_frame, text=nav_text, font=("Arial", 10, "italic")).pack(anchor=tk.W, pady=5)
        
        # SLA Policies Table
        sla_frame = ttk.LabelFrame(action_frame, text="Current SLA Policies", padding=10)
        sla_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        # Create Treeview
        columns = ("Type", "Timeframe", "Status")
        self.sla_tree = ttk.Treeview(sla_frame, columns=columns, show="headings", height=6)
        
        for col in columns:
            self.sla_tree.heading(col, text=col)
            self.sla_tree.column(col, width=200)
        
        # Populate with sample data
        for policy in self.sla_policies:
            self.sla_tree.insert("", tk.END, values=(
                policy["type"], policy["timeframe"], policy["status"]
            ))
        
        self.sla_tree.pack(fill=tk.BOTH, expand=True)
        
        # Verification section
        verify_frame = ttk.LabelFrame(action_frame, text="Verification Checklist", padding=10)
        verify_frame.pack(fill=tk.X, pady=10)
        
        self.verify_vars = []
        checklist = [
            "SLA policies are active and properly configured",
            "SLA KPI Instance records are being created for new cases",
            "All SLA types have defined timeframes",
            "Power Automate connection is established"
        ]
        
        for item in checklist:
            var = tk.BooleanVar()
            self.verify_vars.append(var)
            cb = ttk.Checkbutton(verify_frame, text=item, variable=var)
            cb.pack(anchor=tk.W, pady=2)
        
        # Verify button
        ttk.Button(verify_frame, text="Complete Verification", 
                  command=self.verify_step1).pack(pady=10)
        
    def create_step2_tab(self):
        """Step 2: Identify Key Data Fields"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Step 2: Data Fields")
        
        # Title
        title = tk.Label(frame, text="Identify Key Data Fields", 
                        font=("Arial", 16, "bold"), bg="white", pady=10)
        title.pack(fill=tk.X)
        
        # Create two columns
        content_frame = ttk.Frame(frame)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Case Entity Fields
        case_frame = ttk.LabelFrame(content_frame, text="Case Entity Fields", padding=10)
        case_frame.grid(row=0, column=0, sticky="nsew", padx=5, pady=5)
        
        case_fields = [
            "Case Number",
            "Priority Level",
            "Customer Name/Account",
            "Assigned Engineer",
            "Created Date",
            "SLA Status (In Progress, Nearing Non-compliance, Non-compliant)"
        ]
        
        for i, field in enumerate(case_fields):
            tk.Label(case_frame, text=f"• {field}", anchor=tk.W).pack(anchor=tk.W, pady=3)
        
        # SLA KPI Instance Fields
        kpi_frame = ttk.LabelFrame(content_frame, text="SLA KPI Instance Fields", padding=10)
        kpi_frame.grid(row=0, column=1, sticky="nsew", padx=5, pady=5)
        
        kpi_fields = [
            "Applicable From (SLA start time)",
            "Applicable Until (SLA deadline)",
            "Status (In Progress, Succeeded, Non-compliant)",
            "Warning Time",
            "Failure Time"
        ]
        
        for field in kpi_fields:
            tk.Label(kpi_frame, text=f"• {field}", anchor=tk.W).pack(anchor=tk.W, pady=3)
        
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Sample Data View
        sample_frame = ttk.LabelFrame(frame, text="Sample Case Data", padding=10)
        sample_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.data_text = scrolledtext.ScrolledText(sample_frame, height=10, wrap=tk.WORD)
        self.data_text.pack(fill=tk.BOTH, expand=True)
        
        # Display sample data
        sample_data = {
            "case_number": "CAS-001-2024",
            "priority": "High",
            "customer": "Acme Corp",
            "engineer": "John Smith",
            "created_date": datetime.now().isoformat(),
            "sla_status": "In Progress",
            "sla_kpi": {
                "applicable_from": datetime.now().isoformat(),
                "applicable_until": (datetime.now() + timedelta(hours=24)).isoformat(),
                "status": "In Progress",
                "warning_time": (datetime.now() + timedelta(hours=20)).isoformat(),
                "failure_time": (datetime.now() + timedelta(hours=24)).isoformat()
            }
        }
        
        self.data_text.insert(tk.END, json.dumps(sample_data, indent=2))
        self.data_text.config(state=tk.DISABLED)
        
    def create_step3_tab(self):
        """Step 3: Set Up Power Automate Environment"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Step 3: Power Automate")
        
        # Title
        title = tk.Label(frame, text="Set Up Power Automate Environment", 
                        font=("Arial", 16, "bold"), bg="white", pady=10)
        title.pack(fill=tk.X)
        
        # Configuration steps
        config_frame = ttk.LabelFrame(frame, text="Configuration Steps", padding=15)
        config_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        steps = [
            ("Access", "Navigate to make.poweraplatform.com"),
            ("Environment", "Ensure you're in the same environment as D365"),
            ("Permissions", "Verify 'Environment Maker' role or higher"),
            ("Test Connection", "Create a simple test flow connecting to D365")
        ]
        
        for i, (step, desc) in enumerate(steps):
            step_frame = ttk.Frame(config_frame)
            step_frame.pack(fill=tk.X, pady=5)
            
            tk.Label(step_frame, text=f"{i+1}. {step}:", 
                    font=("Arial", 10, "bold")).pack(anchor=tk.W)
            tk.Label(step_frame, text=f"   {desc}", 
                    font=("Arial", 9)).pack(anchor=tk.W)
        
        # Connection status
        status_frame = ttk.LabelFrame(frame, text="Connection Status", padding=15)
        status_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.connection_status = tk.StringVar(value="Not Connected")
        self.status_label = tk.Label(status_frame, textvariable=self.connection_status,
                                     font=("Arial", 12), fg="red")
        self.status_label.pack(pady=5)
        
        ttk.Button(status_frame, text="Test Connection", 
                  command=self.test_connection).pack(pady=5)
        
        # Flow creation
        flow_frame = ttk.LabelFrame(frame, text="Create Test Flow", padding=15)
        flow_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        tk.Label(flow_frame, text="Flow Name:").pack(anchor=tk.W)
        self.flow_name = ttk.Entry(flow_frame, width=50)
        self.flow_name.insert(0, "D365_SLA_Monitor_Test")
        self.flow_name.pack(fill=tk.X, pady=5)
        
        tk.Label(flow_frame, text="Trigger:").pack(anchor=tk.W)
        self.trigger = ttk.Combobox(flow_frame, values=[
            "When a case is created",
            "When a case is updated",
            "On a schedule (recurring)"
        ], state="readonly", width=48)
        self.trigger.current(0)
        self.trigger.pack(fill=tk.X, pady=5)
        
        ttk.Button(flow_frame, text="Create Flow Template", 
                  command=self.create_flow).pack(pady=10)
        
    def create_dashboard_tab(self):
        """Dashboard: Monitor SLA Performance"""
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Dashboard")
        
        # Title
        title = tk.Label(frame, text="SLA Performance Dashboard", 
                        font=("Arial", 16, "bold"), bg="white", pady=10)
        title.pack(fill=tk.X)
        
        # Statistics
        stats_frame = ttk.Frame(frame)
        stats_frame.pack(fill=tk.X, padx=10, pady=10)
        
        stats = [
            ("Total Cases", len(self.cases), "#4CAF50"),
            ("In Progress", 1, "#2196F3"),
            ("Nearing Non-compliance", 1, "#FF9800"),
            ("Non-compliant", 1, "#F44336")
        ]
        
        for i, (label, value, color) in enumerate(stats):
            stat_box = tk.Frame(stats_frame, bg=color, padx=20, pady=15)
            stat_box.grid(row=0, column=i, padx=5, sticky="ew")
            
            tk.Label(stat_box, text=str(value), font=("Arial", 24, "bold"), 
                    bg=color, fg="white").pack()
            tk.Label(stat_box, text=label, font=("Arial", 10), 
                    bg=color, fg="white").pack()
            
            stats_frame.grid_columnconfigure(i, weight=1)
        
        # Cases Table
        cases_frame = ttk.LabelFrame(frame, text="Active Cases", padding=10)
        cases_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        columns = ("Case #", "Priority", "Customer", "Engineer", "Created", "SLA Status")
        self.cases_tree = ttk.Treeview(cases_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.cases_tree.heading(col, text=col)
            self.cases_tree.column(col, width=150)
        
        # Populate with cases
        for case in self.cases:
            self.cases_tree.insert("", tk.END, values=(
                case["case_number"],
                case["priority"],
                case["customer"],
                case["engineer"],
                case["created_date"].strftime("%Y-%m-%d %H:%M"),
                case["sla_status"]
            ), tags=(case["sla_status"],))
        
        # Color code rows
        self.cases_tree.tag_configure("In Progress", background="#E8F5E9")
        self.cases_tree.tag_configure("Nearing Non-compliance", background="#FFF3E0")
        self.cases_tree.tag_configure("Non-compliant", background="#FFEBEE")
        
        self.cases_tree.pack(fill=tk.BOTH, expand=True)
        
        # Refresh button
        ttk.Button(frame, text="Refresh Dashboard", 
                  command=self.refresh_dashboard).pack(pady=10)
    
    def verify_step1(self):
        """Verify Step 1 completion"""
        all_checked = all(var.get() for var in self.verify_vars)
        if all_checked:
            messagebox.showinfo("Success", "Step 1 verification complete! All checks passed.")
        else:
            messagebox.showwarning("Incomplete", "Please complete all verification items.")
    
    def test_connection(self):
        """Simulate testing Power Automate connection"""
        self.connection_status.set("Testing...")
        self.status_label.config(fg="orange")
        self.root.update()
        self.root.after(2000, self.connection_success)
    
    def connection_success(self):
        """Simulate successful connection"""
        self.connection_status.set("Connected Successfully")
        self.status_label.config(fg="green")
        messagebox.showinfo("Success", "Connection to D365 established successfully!")
    
    def create_flow(self):
        """Create flow template"""
        flow_name = self.flow_name.get()
        trigger = self.trigger.get()
        
        template = f"""
Flow Name: {flow_name}
Trigger: {trigger}

Steps:
1. Get case details from D365
2. Check SLA KPI Instance
3. Calculate time remaining
4. Update SLA status
5. Send notification if needed
        """
        
        messagebox.showinfo("Flow Template Created", template.strip())
    
    def refresh_dashboard(self):
        """Refresh dashboard data"""
        messagebox.showinfo("Refresh", "Dashboard refreshed with latest data!")

if __name__ == "__main__":
    root = tk.Tk()
    app = D365SLAManager(root)
    root.mainloop()
    