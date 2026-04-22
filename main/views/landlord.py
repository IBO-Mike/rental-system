"""
房东视图 - 房源管理、订单管理、消息管理、报表
"""
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from main import db
from main.models.property import Property
from main.models.lease import Lease
from main.models.message import Message
from main.models.news import News
from main.models.repair import Repair
from main.forms.property import PropertyForm
from main.forms.message import NewsForm

landlord_bp = Blueprint('landlord', __name__, url_prefix='/landlord')


def landlord_required(f):
    """房东权限检查装饰器"""
    @wraps(f)
    @login_required
    def decorated_function(*args, **kwargs):
        if not current_user.is_landlord():
            flash('需要房东权限', 'danger')
            return redirect(url_for('common.index'))
        return f(*args, **kwargs)
    return decorated_function


@landlord_bp.route('/dashboard')
@landlord_required
def dashboard():
    """房东仪表板"""
    # 统计数据
    total_properties = Property.query.filter_by(landlord_id=current_user.id).count()
    active_leases = Lease.query.join(Property).filter(
        Property.landlord_id == current_user.id,
        Lease.status == 'active'
    ).count()
    pending_repairs = Repair.query.join(Property).filter(
        Property.landlord_id == current_user.id,
        Repair.status == 'pending'
    ).count()
    unread_messages = Message.query.filter_by(
        receiver_id=current_user.id,
        is_read=False
    ).count()

    return render_template(
        'landlord/dashboard.html',
        total_properties=total_properties,
        active_leases=active_leases,
        pending_repairs=pending_repairs,
        unread_messages=unread_messages
    )


@landlord_bp.route('/properties')
@landlord_required
def properties():
    """房源列表"""
    page = request.args.get('page', 1, type=int)
    properties = Property.query.filter_by(landlord_id=current_user.id).order_by(
        Property.created_at.desc()
    ).paginate(page=page, per_page=10)

    return render_template('landlord/properties.html', properties=properties)


@landlord_bp.route('/property/add', methods=['GET', 'POST'])
@landlord_required
def add_property():
    """添加房源"""
    form = PropertyForm()
    if form.validate_on_submit():
        property_obj = Property(
            title=form.title.data,
            description=form.description.data,
            address=form.address.data,
            district=form.district.data,
            area=form.area.data,
            rooms=form.rooms.data,
            halls=form.halls.data,
            bathrooms=form.bathrooms.data,
            floor=form.floor.data,
            total_floors=form.total_floors.data,
            price=form.price.data,
            deposit=form.deposit.data,
            decoration=form.decoration.data,
            property_type=form.property_type.data,
            status=form.status.data,
            facilities=form.facilities.data if form.facilities.data else [],
            landlord_id=current_user.id
        )
        db.session.add(property_obj)
        db.session.commit()

        flash('房源发布成功！', 'success')
        return redirect(url_for('landlord.properties'))

    return render_template('landlord/add_property.html', form=form)


@landlord_bp.route('/property/<int:property_id>/edit', methods=['GET', 'POST'])
@landlord_required
def edit_property(property_id):
    """编辑房源"""
    property_obj = Property.query.get_or_404(property_id)

    if property_obj.landlord_id != current_user.id:
        flash('权限不足', 'danger')
        return redirect(url_for('common.index'))

    form = PropertyForm()
    if form.validate_on_submit():
        property_obj.title = form.title.data
        property_obj.description = form.description.data
        property_obj.address = form.address.data
        property_obj.district = form.district.data
        property_obj.area = form.area.data
        property_obj.rooms = form.rooms.data
        property_obj.halls = form.halls.data
        property_obj.bathrooms = form.bathrooms.data
        property_obj.floor = form.floor.data
        property_obj.total_floors = form.total_floors.data
        property_obj.price = form.price.data
        property_obj.deposit = form.deposit.data
        property_obj.decoration = form.decoration.data
        property_obj.property_type = form.property_type.data
        property_obj.status = form.status.data
        property_obj.facilities = form.facilities.data if form.facilities.data else []

        db.session.commit()
        flash('房源更新成功！', 'success')
        return redirect(url_for('landlord.properties'))
    elif request.method == 'GET':
        form.title.data = property_obj.title
        form.description.data = property_obj.description
        form.address.data = property_obj.address
        form.district.data = property_obj.district
        form.area.data = property_obj.area
        form.rooms.data = property_obj.rooms
        form.halls.data = property_obj.halls
        form.bathrooms.data = property_obj.bathrooms
        form.floor.data = property_obj.floor
        form.total_floors.data = property_obj.total_floors
        form.price.data = property_obj.price
        form.deposit.data = property_obj.deposit
        form.decoration.data = property_obj.decoration
        form.property_type.data = property_obj.property_type
        form.status.data = property_obj.status
        form.facilities.data = property_obj.facilities or []

    return render_template('landlord/edit_property.html', form=form, property=property_obj)


@landlord_bp.route('/property/<int:property_id>/delete', methods=['POST'])
@landlord_required
def delete_property(property_id):
    """删除房源"""
    property_obj = Property.query.get_or_404(property_id)

    if property_obj.landlord_id != current_user.id:
        flash('权限不足', 'danger')
        return redirect(url_for('common.index'))

    db.session.delete(property_obj)
    db.session.commit()
    flash('房源已删除', 'success')
    return redirect(url_for('landlord.properties'))


@landlord_bp.route('/leases')
@landlord_required
def leases():
    """租赁合同列表"""
    page = request.args.get('page', 1, type=int)
    leases = Lease.query.join(Property).filter(
        Property.landlord_id == current_user.id
    ).order_by(Lease.created_at.desc()).paginate(page=page, per_page=10)

    return render_template('landlord/leases.html', leases=leases)


@landlord_bp.route('/repairs')
@landlord_required
def repairs():
    """维修申请列表"""
    page = request.args.get('page', 1, type=int)
    repairs = Repair.query.join(Property).filter(
        Property.landlord_id == current_user.id
    ).order_by(Repair.created_at.desc()).paginate(page=page, per_page=10)

    return render_template('landlord/repairs.html', repairs=repairs)


@landlord_bp.route('/repair/<int:repair_id>/reply', methods=['POST'])
@landlord_required
def reply_repair(repair_id):
    """回复维修申请"""
    repair = Repair.query.get_or_404(repair_id)

    if repair.property.landlord_id != current_user.id:
        flash('权限不足', 'danger')
        return redirect(url_for('landlord.repairs'))

    reply = request.form.get('reply')
    status = request.form.get('status')

    repair.landlord_reply = reply
    if status:
        repair.status = status

    db.session.commit()
    flash('已回复维修申请', 'success')
    return redirect(url_for('landlord.repairs'))


@landlord_bp.route('/messages')
@landlord_required
def messages():
    """消息列表"""
    page = request.args.get('page', 1, type=int)
    messages = Message.query.filter_by(receiver_id=current_user.id).order_by(
        Message.created_at.desc()
    ).paginate(page=page, per_page=15)

    return render_template('landlord/messages.html', messages=messages)


@landlord_bp.route('/news')
@landlord_required
def news():
    """新闻列表"""
    page = request.args.get('page', 1, type=int)
    news = News.query.filter_by(landlord_id=current_user.id).order_by(
        News.created_at.desc()
    ).paginate(page=page, per_page=10)

    return render_template('landlord/news.html', news=news)


@landlord_bp.route('/news/add', methods=['GET', 'POST'])
@landlord_required
def add_news():
    """发布新闻"""
    form = NewsForm()
    if form.validate_on_submit():
        news = News(
            title=form.title.data,
            content=form.content.data,
            news_type=form.news_type.data,
            landlord_id=current_user.id
        )
        db.session.add(news)
        db.session.commit()

        flash('新闻发布成功！', 'success')
        return redirect(url_for('landlord.news'))

    return render_template('landlord/add_news.html', form=form)


@landlord_bp.route('/reports')
@landlord_required
def reports():
    """报表统计"""
    # 获取房东的统计数据
    total_properties = Property.query.filter_by(landlord_id=current_user.id).count()
    available_properties = Property.query.filter_by(
        landlord_id=current_user.id, status='available'
    ).count()
    rented_properties = Property.query.filter_by(
        landlord_id=current_user.id, status='rented'
    ).count()

    occupancy_rate = (rented_properties / total_properties * 100) if total_properties > 0 else 0

    # 获取租赁统计
    active_leases = Lease.query.join(Property).filter(
        Property.landlord_id == current_user.id,
        Lease.status == 'active'
    ).all()

    total_income = sum(lease.monthly_rent for lease in active_leases)

    return render_template(
        'landlord/reports.html',
        total_properties=total_properties,
        available_properties=available_properties,
        rented_properties=rented_properties,
        occupancy_rate=occupancy_rate,
        active_leases=active_leases,
        total_income=total_income
    )

