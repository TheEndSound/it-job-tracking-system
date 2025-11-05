from flask import Flask, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_wtf import FlaskForm
from wtforms import StringField, IntegerField, TextAreaField, SubmitField
from wtforms.validators import DataRequired
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'jobs.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# 确保instance文件夹存在
os.makedirs(app.instance_path, exist_ok=True)

db = SQLAlchemy(app)

# 定义工作岗位模型
class Job(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    company_name = db.Column(db.String(100), nullable=False)
    job_title = db.Column(db.String(100), nullable=False)
    salary = db.Column(db.String(50), nullable=False)
    requirements = db.Column(db.Text, nullable=False)
    location = db.Column(db.String(100))
    description = db.Column(db.Text)
    apply_link = db.Column(db.String(200))

# 添加岗位表单
class JobForm(FlaskForm):
    company_name = StringField('企业名称', validators=[DataRequired()])
    job_title = StringField('岗位名称', validators=[DataRequired()])
    salary = StringField('薪资范围', validators=[DataRequired()])
    requirements = TextAreaField('具体要求', validators=[DataRequired()])
    location = StringField('工作地点')
    description = TextAreaField('岗位描述')
    apply_link = StringField('申请链接')
    submit = SubmitField('提交')

# 首页/岗位列表
@app.route('/', methods=['GET', 'POST'])
def index():
    # 搜索和筛选功能
    search_query = request.args.get('search', '')
    filter_field = request.args.get('filter', 'all')
    
    query = Job.query
    
    if search_query:
        if filter_field == 'all':
            query = query.filter(
                (Job.company_name.contains(search_query)) |
                (Job.job_title.contains(search_query)) |
                (Job.requirements.contains(search_query))
            )
        elif filter_field == 'company':
            query = query.filter(Job.company_name.contains(search_query))
        elif filter_field == 'job':
            query = query.filter(Job.job_title.contains(search_query))
    
    jobs = query.all()
    return render_template('index.html', jobs=jobs, search_query=search_query, filter_field=filter_field)

# 添加岗位
@app.route('/add', methods=['GET', 'POST'])
def add_job():
    form = JobForm()
    if form.validate_on_submit():
        job = Job(
            company_name=form.company_name.data,
            job_title=form.job_title.data,
            salary=form.salary.data,
            requirements=form.requirements.data,
            location=form.location.data,
            description=form.description.data,
            apply_link=form.apply_link.data
        )
        db.session.add(job)
        db.session.commit()
        flash('岗位添加成功！')
        return redirect(url_for('index'))
    return render_template('add_job.html', form=form)

# 编辑岗位
@app.route('/edit/<int:job_id>', methods=['GET', 'POST'])
def edit_job(job_id):
    job = Job.query.get_or_404(job_id)
    form = JobForm(obj=job)
    if form.validate_on_submit():
        form.populate_obj(job)
        db.session.commit()
        flash('岗位信息已更新！')
        return redirect(url_for('index'))
    return render_template('edit_job.html', form=form, job_id=job_id)

# 删除岗位
@app.route('/delete/<int:job_id>', methods=['POST'])
def delete_job(job_id):
    job = Job.query.get_or_404(job_id)
    db.session.delete(job)
    db.session.commit()
    flash('岗位已删除！')
    return redirect(url_for('index'))

# 查看岗位详情
@app.route('/detail/<int:job_id>')
def job_detail(job_id):
    job = Job.query.get_or_404(job_id)
    return render_template('job_detail.html', job=job)

if __name__ == '__main__':
    app.run(debug=True)